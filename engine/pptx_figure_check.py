#!/usr/bin/env python3
"""pptx_figure_check.py - EdgePublish figure geometry checker for PPTX page books (Template T2).

Reads the shapes of every slide (one slide = one book page), classifies them into
wires, arrowheads, blocks, regions, junction dots and labels, and applies the
DRAWING-SPEC rules of the EdgePublish Master Specification (chapter 03).

The checker only judges geometry. Whether a wire is connected to the right block
(Connectivity, TEC-03) is judged by a person looking at the page.

Usage
  python pptx_figure_check.py check BOOK.pptx --out results.json [--pages 80-84]
  python pptx_figure_check.py crops BOOK.pdf results.json --out crops_dir
  python pptx_figure_check.py selftest

Exit code 1 when any finding exists, when an input is missing or unreadable,
or when the selftest does not behave as expected. A missing input is never a PASS.
"""
import argparse
import json
import math
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict

EMU = 914400.0
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RULES = os.path.join(HERE, 'rules', 'figure_geometry.json')

FONT_FILES = {
    ('liberation sans', False): '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    ('liberation sans', True): '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ('liberation mono', False): '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf',
    ('liberation mono', True): '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',
    ('dejavu sans', False): '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    ('dejavu sans', True): '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    ('dejavu sans mono', False): '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
    ('dejavu sans mono', True): '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',
}
ALIASES = {'arial': 'liberation sans', 'helvetica': 'liberation sans', 'calibri': 'liberation sans',
           'courier new': 'liberation mono', 'consolas': 'liberation mono'}
_font_cache = {}


def fail(msg):
    print('FAIL  ' + msg)
    sys.exit(1)


# ------------------------------------------------------------------ geometry helpers
def seg_len(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def pt_seg_dist(px, py, s):
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy)), t


def rect_dist(px, py, r):
    """Distance from a point to the boundary of an axis-aligned rect (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = r
    inside = x0 < px < x1 and y0 < py < y1
    if inside:
        return min(px - x0, x1 - px, py - y0, y1 - py), True
    dx = max(x0 - px, 0, px - x1)
    dy = max(y0 - py, 0, py - y1)
    return math.hypot(dx, dy), False


def poly_edges(pts):
    return [(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1])
            for i in range(len(pts))]


def poly_dist(px, py, pts):
    return min(pt_seg_dist(px, py, e)[0] for e in poly_edges(pts))


def point_in_poly(px, py, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xc = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xc:
                inside = not inside
    return inside


def clip_len_in_rect(s, r):
    """Length of segment s inside the open rect r (Liang-Barsky)."""
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - r[0]), (dx, r[2] - x1), (-dy, y1 - r[1]), (dy, r[3] - y1)):
        if p == 0:
            if q <= 0:
                return 0.0
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return 0.0
            t0 = max(t0, t)
        else:
            if t < t0:
                return 0.0
            t1 = min(t1, t)
    return max(0.0, t1 - t0) * seg_len(s)


def rect_overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w, h


def contains(a, b, tol=0.0):
    return a[0] - tol <= b[0] and a[1] - tol <= b[1] and a[2] + tol >= b[2] and a[3] + tol >= b[3]


def shrink(r, d):
    return (r[0] + d, r[1] + d, r[2] - d, r[3] - d)


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


# ------------------------------------------------------------------ PPTX reading
def slide_order(z):
    pres = z.read('ppt/presentation.xml').decode('utf-8')
    rels = z.read('ppt/_rels/presentation.xml.rels').decode('utf-8')
    rid = {}
    for t in re.findall(r'<Relationship [^>]*>', rels):
        i = re.search(r'Id="([^"]+)"', t)
        g = re.search(r'Target="([^"]+)"', t)
        if i and g:
            rid[i.group(1)] = g.group(1)
    size = re.search(r'<p:sldSz cx="(\d+)" cy="(\d+)"', pres)
    order = ['ppt/' + rid[r].lstrip('/').replace('ppt/', '')
             for r in re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres)]
    return order, (int(size.group(1)) / EMU, int(size.group(2)) / EMU)


def _attr(tag, name, default=None):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else default


def parse_xfrm(xml):
    m = re.search(r'<a:xfrm([^>]*)>(.*?)</a:xfrm>', xml, re.S)
    if not m:
        return None
    head, body = m.group(1), m.group(2)
    off = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"', body)
    ext = re.search(r'<a:ext cx="(\d+)" cy="(\d+)"', body)
    cho = re.search(r'<a:chOff x="(-?\d+)" y="(-?\d+)"', body)
    che = re.search(r'<a:chExt cx="(\d+)" cy="(\d+)"', body)
    return {
        'x': int(off.group(1)) / EMU if off else 0.0, 'y': int(off.group(2)) / EMU if off else 0.0,
        'cx': int(ext.group(1)) / EMU if ext else 0.0, 'cy': int(ext.group(2)) / EMU if ext else 0.0,
        'chx': int(cho.group(1)) / EMU if cho else None, 'chy': int(cho.group(2)) / EMU if cho else None,
        'chcx': int(che.group(1)) / EMU if che else None, 'chcy': int(che.group(2)) / EMU if che else None,
        'flipH': _attr(head, 'flipH') == '1', 'flipV': _attr(head, 'flipV') == '1',
        'rot': int(_attr(head, 'rot', '0')) / 60000.0,
    }


def group_transform(xf):
    """Return a function mapping child coordinates to parent coordinates."""
    if not xf or not xf['chcx'] or not xf['chcy'] or xf['chcx'] == 0 or xf['chcy'] == 0:
        return lambda x, y: (x, y)
    sx = xf['cx'] / xf['chcx'] if xf['chcx'] else 1.0
    sy = xf['cy'] / xf['chcy'] if xf['chcy'] else 1.0
    return lambda x, y: (xf['x'] + (x - xf['chx']) * sx, xf['y'] + (y - xf['chy']) * sy)


def iter_shapes(xml, tf=lambda x, y: (x, y)):
    """Yield (kind, xml, transform) for every p:sp in tree order, applying group transforms."""
    pos = 0
    pat = re.compile(r'<p:(sp|grpSp|cxnSp|pic)>|<p:(sp|grpSp|cxnSp|pic) ')
    while True:
        m = pat.search(xml, pos)
        if not m:
            return
        tag = m.group(1) or m.group(2)
        start = m.start()
        depth, i = 0, start
        open_re = re.compile(r'<p:' + tag + r'[ >]|</p:' + tag + r'>')
        for mm in open_re.finditer(xml, start):
            if mm.group(0).startswith('</'):
                depth -= 1
                if depth == 0:
                    i = mm.end()
                    break
            else:
                depth += 1
        block = xml[start:i]
        if tag == 'grpSp':
            gp = re.search(r'<p:grpSpPr>(.*?)</p:grpSpPr>', block, re.S)
            gxf = parse_xfrm(gp.group(1)) if gp else None
            g = group_transform(gxf)
            inner_start = block.find('</p:grpSpPr>')
            inner = block[inner_start:] if inner_start >= 0 else block
            yield from iter_shapes(inner, (lambda f, h: (lambda x, y: f(*h(x, y))))(tf, g))
        else:
            yield tag, block, tf
        pos = i


def parse_paths(block, xf):
    out = []
    for pm in re.finditer(r'<a:path([^>]*)>(.*?)</a:path>', block, re.S):
        head, body = pm.group(1), pm.group(2)
        pw = _attr(head, 'w')
        ph = _attr(head, 'h')
        sx = xf['cx'] / (int(pw) / EMU) if pw and int(pw) > 0 else 1.0
        sy = xf['cy'] / (int(ph) / EMU) if ph and int(ph) > 0 else 1.0
        pts, closed = [], '<a:close/>' in body
        for cm in re.finditer(r'<a:(moveTo|lnTo)>\s*<a:pt x="(-?\d+)" y="(-?\d+)"/>', body):
            x = int(cm.group(2)) / EMU * sx
            y = int(cm.group(3)) / EMU * sy
            if xf['flipH']:
                x = xf['cx'] - x
            if xf['flipV']:
                y = xf['cy'] - y
            pts.append((xf['x'] + x, xf['y'] + y))
        if re.search(r'<a:(cubicBezTo|quadBezTo|arcTo)', body):
            closed = closed  # curves are kept as their anchor points only
        if pts:
            out.append((pts, closed))
    return out


def has_line(block):
    ln = re.search(r'<a:ln\b([^>]*)(/>|>(.*?)</a:ln>)', block, re.S)
    if not ln:
        return False, 0.0
    if ln.group(3) and '<a:noFill/>' in ln.group(3):
        return False, 0.0
    w = _attr(ln.group(1), 'w')
    return True, (int(w) / EMU if w else 9525 / EMU)


def fill_color(block):
    sp = re.search(r'<p:spPr>(.*?)</p:spPr>', block, re.S)
    body = sp.group(1) if sp else ''
    body = re.sub(r'<a:ln\b.*?</a:ln>', '', body, flags=re.S)
    if '<a:noFill/>' in body:
        return None
    c = re.search(r'<a:solidFill>\s*<a:srgbClr val="([0-9A-Fa-f]{6})"', body)
    return c.group(1).upper() if c else None


def line_end_arrows(block, segs, sid, lw):
    """Arrowheads drawn by the line itself (a:headEnd / a:tailEnd), returned as triangles."""
    out = []
    ln = re.search(r'<a:ln\b.*?</a:ln>', block, re.S)
    if not ln or not segs:
        return out
    size = {'sm': 2.0, 'med': 3.0, 'lg': 5.0}
    for tag, seg, at_end in (('tailEnd', segs[-1], True), ('headEnd', segs[0], False)):
        m = re.search(r'<a:' + tag + r'\b([^>]*)/?>', ln.group(0))
        if not m or _attr(m.group(1), 'type', 'none') == 'none':
            continue
        L = size.get(_attr(m.group(1), 'len', 'med'), 3.0) * max(lw, 0.75 / 72)
        Wd = size.get(_attr(m.group(1), 'w', 'med'), 3.0) * max(lw, 0.75 / 72)
        x1, y1, x2, y2 = seg if at_end else (seg[2], seg[3], seg[0], seg[1])
        d = math.hypot(x2 - x1, y2 - y1) or 1.0
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        bx, by = x2 - ux * L, y2 - uy * L
        out.append({'id': sid + ' [' + tag + ']',
                    'pts': [(x2, y2), (bx - uy * Wd / 2, by + ux * Wd / 2), (bx + uy * Wd / 2, by - ux * Wd / 2)]})
    return out


def get_font(face, bold, size_pt):
    key = (face, bold, round(size_pt, 2))
    if key in _font_cache:
        return _font_cache[key]
    from PIL import ImageFont
    f = ALIASES.get(face.lower(), face.lower())
    path = FONT_FILES.get((f, bold)) or FONT_FILES[('liberation sans', bold)]
    font = ImageFont.truetype(path, max(1, int(round(size_pt * 20))))   # 20x for precision
    _font_cache[key] = font
    return font


def text_extent(block, xf):
    """Ink-free layout box of the text in a text shape (inches), or None."""
    body = re.search(r'<p:txBody>(.*?)</p:txBody>', block, re.S)
    if not body or '<a:t>' not in body.group(1):
        return None, ''
    tb = body.group(1)
    bp = re.search(r'<a:bodyPr([^>]*)', tb)
    bpa = bp.group(1) if bp else ''
    ins = {k: (int(_attr(bpa, k)) / EMU if _attr(bpa, k) is not None else d)
           for k, d in (('lIns', 0.1), ('rIns', 0.1), ('tIns', 0.05), ('bIns', 0.05))}
    anchor = _attr(bpa, 'anchor', 't')
    wrap = _attr(bpa, 'wrap', 'square')
    lines = []
    texts = []
    for pm in re.finditer(r'<a:p>(.*?)</a:p>|<a:p/>', tb, re.S):
        p = pm.group(1) or ''
        algn = _attr(p, 'algn', 'l') if re.search(r'<a:pPr[^>]*algn=', p) else 'l'
        m = re.search(r'<a:pPr[^>]*algn="(\w+)"', p)
        algn = m.group(1) if m else 'l'
        width, size = 0.0, 0.0
        for rm in re.finditer(r'<a:r>(.*?)</a:r>', p, re.S):
            r = rm.group(1)
            t = re.search(r'<a:t>([^<]*)</a:t>', r)
            if not t:
                continue
            txt = (t.group(1).replace('&amp;', '&').replace('&lt;', '<')
                   .replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'"))
            rp = re.search(r'<a:rPr([^>]*)', r)
            rpa = rp.group(1) if rp else ''
            sz = int(_attr(rpa, 'sz', '1800')) / 100.0
            bold = _attr(rpa, 'b') == '1'
            face = re.search(r'<a:latin typeface="([^"]+)"', r)
            font = get_font(face.group(1) if face else 'Liberation Sans', bold, sz)
            width += font.getlength(txt) / 20.0 / 72.0
            size = max(size, sz)
            texts.append(txt)
        end = re.search(r'<a:endParaRPr[^>]*sz="(\d+)"', p)
        if size == 0 and end:
            size = int(end.group(1)) / 100.0
        lines.append((width, size, algn))
    if not texts:
        return None, ''
    bx0, bx1 = xf['x'] + ins['lIns'], xf['x'] + xf['cx'] - ins['rIns']
    if wrap != 'none' and bx1 > bx0:
        # wrapped text: each paragraph takes as many lines as its width needs inside the box
        avail = bx1 - bx0
        lines = [(min(w, avail), s, a) for w, s, a in lines for _ in range(max(1, math.ceil(w / avail)))]
    total_h = sum(s * 1.17 / 72.0 for _, s, _ in lines)
    max_w = max(w for w, _, _ in lines)
    by0, by1 = xf['y'] + ins['tIns'], xf['y'] + xf['cy'] - ins['bIns']
    if anchor == 'ctr':
        ty0 = (by0 + by1) / 2 - total_h / 2
    elif anchor == 'b':
        ty0 = by1 - total_h
    else:
        ty0 = by0
    algns = Counter(a for _, _, a in lines)
    a = algns.most_common(1)[0][0]
    if a == 'ctr':
        tx0 = (bx0 + bx1) / 2 - max_w / 2
    elif a == 'r':
        tx0 = bx1 - max_w
    else:
        tx0 = bx0
    # trim the empty band above cap height and below baseline so that touching boxes do not count
    size_in = (lines[0][1] or 10) / 72.0
    return (tx0, ty0 + 0.12 * size_in, tx0 + max_w, ty0 + total_h - 0.12 * size_in), ' '.join(texts)


def read_page(block_list, slide_w, slide_h, cfg):
    """Classify shapes of one page."""
    page = {'wires': [], 'arrows': [], 'blocks': [], 'regions': [], 'dots': [], 'labels': [],
            'size': (slide_w, slide_h)}
    amax = cfg['arrowhead_max_size']
    dmax = cfg['WIR-05']['dot_max_size']
    for kind, block, tf in block_list:
        if kind not in ('sp', 'cxnSp'):
            continue
        sp = re.search(r'<p:spPr>(.*?)</p:spPr>', block, re.S)
        if not sp:
            continue
        xf = parse_xfrm(sp.group(1))
        if xf is None:
            continue
        x0, y0 = tf(xf['x'], xf['y'])
        x1, y1 = tf(xf['x'] + xf['cx'], xf['y'] + xf['cy'])
        xf = dict(xf, x=x0, y=y0, cx=x1 - x0, cy=y1 - y0)
        name = re.search(r'<p:cNvPr id="(\d+)" name="([^"]*)"', block)
        sid = f'{name.group(2)} (id {name.group(1)})' if name else '?'
        line, lw = has_line(block)
        fill = fill_color(block)
        dashed = bool(re.search(r'<a:ln\b[^>]*>.*?<a:prstDash val="(?!solid)', block, re.S))
        prst = re.search(r'<a:prstGeom prst="(\w+)"', block)
        prst = prst.group(1) if prst else None
        ext, txt = text_extent(block, xf)
        if ext and round(xf['rot']) % 180 == 90:
            cx, cy = xf['x'] + xf['cx'] / 2, xf['y'] + xf['cy'] / 2
            hw, hh = (ext[3] - ext[1]) / 2, (ext[2] - ext[0]) / 2
            ext = (cx - hw, cy - hh, cx + hw, cy + hh)
        if ext:
            page['labels'].append({'id': sid, 'box': ext, 'text': txt})
        if 'custGeom' in block:
            for pts, closed in parse_paths(block, xf):
                if closed and len(pts) >= 3:
                    bb = bbox(pts)
                    if max(bb[2] - bb[0], bb[3] - bb[1]) <= amax and fill and len(pts) <= 4:
                        page['arrows'].append({'id': sid, 'pts': pts})
                    elif line:
                        page['blocks'].append({'id': sid, 'box': bb, 'poly': pts, 'fill': fill, 'dashed': dashed})
                    elif fill:
                        page['regions'].append({'id': sid, 'box': bb, 'poly': pts, 'fill': fill})
                elif line:
                    segs = [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1)]
                    page['wires'].append({'id': sid, 'segs': segs, 'w': lw, 'dashed': dashed})
                    page['arrows'] += line_end_arrows(block, segs, sid, lw)
        elif prst == 'line' or kind == 'cxnSp':
            if line:
                ax, ay, bx, by = xf['x'], xf['y'], xf['x'] + xf['cx'], xf['y'] + xf['cy']
                if xf['flipH']:
                    ax, bx = bx, ax
                if xf['flipV']:
                    ay, by = by, ay
                page['wires'].append({'id': sid, 'segs': [(ax, ay, bx, by)], 'w': lw, 'dashed': dashed})
                page['arrows'] += line_end_arrows(block, [(ax, ay, bx, by)], sid, lw)
        elif prst == 'ellipse' and max(xf['cx'], xf['cy']) <= dmax:
            page['dots'].append({'id': sid, 'c': (xf['x'] + xf['cx'] / 2, xf['y'] + xf['cy'] / 2),
                                 'r': max(xf['cx'], xf['cy']) / 2, 'fill': fill})
        elif prst in ('rect', 'roundRect', 'ellipse', 'flowChartDecision', 'trapezoid', 'triangle',
                      'flowChartProcess', 'hexagon', 'diamond') and xf['cx'] > 0 and xf['cy'] > 0:
            r = (xf['x'], xf['y'], xf['x'] + xf['cx'], xf['y'] + xf['cy'])
            if prst == 'ellipse':
                cx, cy, rx, ry = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) / 2, (r[3] - r[1]) / 2
                poly = [(cx + rx * math.cos(k * math.pi / 24), cy + ry * math.sin(k * math.pi / 24)) for k in range(48)]
            else:
                poly = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
            if line:
                page['blocks'].append({'id': sid, 'box': r, 'poly': poly, 'fill': fill, 'dashed': dashed})
            elif fill and not ext:
                page['regions'].append({'id': sid, 'box': r, 'poly': poly, 'fill': fill})
    # a block that holds another block is a container (frame, stage band, group outline)
    # A block is a container (frame, card, panel, stage band) when it holds another block,
    # a whole wire, or two or more whole labels. Wires and labels inside a panel are its content.
    for b in page['blocks']:
        area = (b['box'][2] - b['box'][0]) * (b['box'][3] - b['box'][1])
        holds_block = any(o is not b and contains(b['box'], o['box'], 1e-4) and
                          (o['box'][2] - o['box'][0]) * (o['box'][3] - o['box'][1]) < area
                          for o in page['blocks'])
        holds_wire = any(all(contains(b['box'], (min(sg[0], sg[2]), min(sg[1], sg[3]), max(sg[0], sg[2]), max(sg[1], sg[3])), 1e-3)
                             for sg in w['segs']) and sum(seg_len(sg) for sg in w['segs']) > 0.3
                         for w in page['wires'])
        n_labels = sum(1 for L in page['labels'] if contains(b['box'], L['box'], 0.02))
        b['container'] = holds_block or holds_wire or n_labels >= 2
    return page


# ------------------------------------------------------------------ rules
def arrow_geom(a):
    """Tip point, base midpoint and head length of a triangular arrowhead."""
    # The tip is the apex of the isosceles triangle: the vertex whose two sides are most nearly equal.
    # (The base may be longer or shorter than the sides, so side length alone does not identify it.)
    pts = a['pts'][:3]
    best = None
    for i in range(3):
        o = [pts[j] for j in range(3) if j != i]
        d1 = math.hypot(pts[i][0] - o[0][0], pts[i][1] - o[0][1])
        d2 = math.hypot(pts[i][0] - o[1][0], pts[i][1] - o[1][1])
        diff = abs(d1 - d2)
        if best is None or diff < best[0]:
            best = (diff, i, o)
    _, i, o = best
    tip = pts[i]
    mid = ((o[0][0] + o[1][0]) / 2, (o[0][1] + o[1][1]) / 2)
    return tip, mid, math.hypot(tip[0] - mid[0], tip[1] - mid[1])


def check_page(page, cfg, pno):
    T = cfg['tolerance']
    F = []

    def add(rule, ids, box, detail):
        F.append({'page': pno, 'rule': rule, 'shapes': ids,
                  'box': [round(v, 3) for v in box], 'detail': detail})

    artifacts = []
    blocks = page['blocks']
    solid = [b for b in blocks if not b['container']]
    wires, arrows, dots, labels = page['wires'], page['arrows'], page['dots'], page['labels']
    W, H = page['size']
    agl = [(a, *arrow_geom(a)) for a in arrows]
    allsegs = [(w, s) for w in wires for s in w['segs']]

    def near_block_edge(px, py, tol):
        for b in blocks:
            if poly_dist(px, py, b['poly']) <= tol:
                return b
        return None

    def near_wire(px, py, tol, exclude):
        for w, s in allsegs:
            if w is exclude:
                continue
            if pt_seg_dist(px, py, s)[0] <= tol:
                return w
        return None

    def near_region(px, py, tol):
        for r in page['regions']:
            if poly_dist(px, py, r['poly']) <= tol:
                return r
        return None

    def near_label(px, py, tol):
        for L in labels:
            if rect_dist(px, py, L['box'])[0] <= tol:
                return L
        return None

    def arrow_at(px, py, tol):
        for a, tip, mid, hl in agl:
            if math.hypot(px - mid[0], py - mid[1]) <= tol or math.hypot(px - tip[0], py - tip[1]) <= tol:
                return a, tip, mid, hl
        return None

    # WIR-10 zero-length wire, WIR-01 diagonal segment
    for w in wires:
        for s in w['segs']:
            if seg_len(s) < cfg['WIR-10']['min_length']:
                artifacts.append(w['id'])   # invisible zero-length path; counted, not a finding
                continue
            if cfg['WIR-01']['enabled'] and abs(s[2] - s[0]) > T['axis'] and abs(s[3] - s[1]) > T['axis']:
                add('WIR-01', [w['id']], bbox([(s[0], s[1]), (s[2], s[3])]),
                    'segment is neither horizontal nor vertical')

    # classify free-standing straight rules (table rules, footer rule) so they do not count as wires
    def is_rule(w):
        if len(w['segs']) != 1:
            return False
        s = w['segs'][0]
        straight = abs(s[3] - s[1]) <= T['axis'] or abs(s[2] - s[0]) <= T['axis']
        if seg_len(s) < 0.5 or not straight:
            return False
        ends = [(s[0], s[1]), (s[2], s[3])]
        if any(arrow_at(x, y, T['attach']) for x, y in ends):
            return False
        # a long straight line that ends on no block is a rule (table rule, footer rule, grid line)
        if not any(near_block_edge(x, y, T['attach']) for x, y in ends):
            return True
        # grid lines of tables and pipeline charts run along the edges of cells
        return any(poly_dist((s[0] + s[2]) / 2, (s[1] + s[3]) / 2, b['poly']) <= cfg['WIR-08']['gap'] for b in blocks)

    figwires = [w for w in wires if not is_rule(w) and seg_len(w['segs'][0]) >= cfg['WIR-10']['min_length']]
    rules = [w for w in wires if is_rule(w)]

    # WIR-02 floating end
    if cfg['WIR-02']['enabled']:
        for w in figwires:
            s0, s1 = w['segs'][0], w['segs'][-1]
            for (x, y) in ((s0[0], s0[1]), (s1[2], s1[3])):
                if near_block_edge(x, y, T['attach']) or near_wire(x, y, T['attach'], w) \
                        or arrow_at(x, y, T['attach']) or near_label(x, y, T['attach_label']) \
                        or near_region(x, y, T['attach']) \
                        or any(math.hypot(x - d['c'][0], y - d['c'][1]) <= d['r'] + T['attach'] for d in dots):
                    continue
                add('WIR-02', [w['id']], (x - .08, y - .08, x + .08, y + .08),
                    'wire end touches no block, wire, arrowhead, dot or label')

    # WIR-07 wire through or into a solid block
    if cfg['WIR-07']['enabled']:
        for w in figwires:
            start = (w['segs'][0][0], w['segs'][0][1])
            for s in w['segs']:
                for b in solid:
                    if b.get('dashed') or (point_in_poly(start[0], start[1], b['poly']) and
                                           poly_dist(start[0], start[1], b['poly']) > T['attach']):
                        continue
                    inside = clip_len_in_rect(s, shrink(b['box'], T['attach']))
                    if inside > cfg['WIR-07']['min_inside']:
                        if len(b['poly']) != 4 or not all(p in b['poly'] for p in b['poly']):
                            pass
                        mid = ((s[0] + s[2]) / 2, (s[1] + s[3]) / 2)
                        if len(b['poly']) > 4 or b['poly'] != [(b['box'][0], b['box'][1]), (b['box'][2], b['box'][1]),
                                                               (b['box'][2], b['box'][3]), (b['box'][0], b['box'][3])]:
                            # non-rectangular block: confirm with the polygon itself
                            steps = [i / 20 for i in range(1, 20)]
                            if not any(point_in_poly(s[0] + t * (s[2] - s[0]), s[1] + t * (s[3] - s[1]), b['poly'])
                                       and poly_dist(s[0] + t * (s[2] - s[0]), s[1] + t * (s[3] - s[1]), b['poly'])
                                       > T['attach'] for t in steps):
                                continue
                        add('WIR-07', [w['id'], b['id']], b['box'],
                            f'wire runs {inside:.3f} in inside block')

    # WIR-09 collinear overlap of different wires
    if cfg['WIR-09']['enabled']:
        hs = []
        for w in figwires:
            for s in w['segs']:
                if abs(s[1] - s[3]) <= T['axis']:
                    hs.append(('h', s[1], min(s[0], s[2]), max(s[0], s[2]), w))
                elif abs(s[0] - s[2]) <= T['axis']:
                    hs.append(('v', s[0], min(s[1], s[3]), max(s[1], s[3]), w))
        seen = set()
        for i in range(len(hs)):
            for j in range(i + 1, len(hs)):
                a, b = hs[i], hs[j]
                if a[0] != b[0] or a[4] is b[4] or abs(a[1] - b[1]) > T['on_line']:
                    continue
                ea = [(a[4]['segs'][0][0], a[4]['segs'][0][1]), (a[4]['segs'][-1][2], a[4]['segs'][-1][3])]
                eb = [(b[4]['segs'][0][0], b[4]['segs'][0][1]), (b[4]['segs'][-1][2], b[4]['segs'][-1][3])]
                if any(math.hypot(p[0] - q[0], p[1] - q[1]) <= T['attach'] for p in ea for q in eb):
                    continue
                ov = min(a[3], b[3]) - max(a[2], b[2])
                if ov > cfg['WIR-09']['min_overlap']:
                    key = tuple(sorted((a[4]['id'], b[4]['id'])))
                    if key in seen:
                        continue
                    seen.add(key)
                    lo, hi = max(a[2], b[2]), min(a[3], b[3])
                    box = (lo, a[1] - .03, hi, a[1] + .03) if a[0] == 'h' else (a[1] - .03, lo, a[1] + .03, hi)
                    add('WIR-09', list(key), box, f'two wires share {ov:.3f} in of the same track')

    # WIR-08 wire hugging a block edge
    if cfg['WIR-08']['enabled']:
        g, run = cfg['WIR-08']['gap'], cfg['WIR-08']['min_run']
        for w in figwires:
            ends = [(w['segs'][0][0], w['segs'][0][1]), (w['segs'][-1][2], w['segs'][-1][3])]
            if not any(arrow_at(x, y, T['attach']) for x, y in ends):
                continue
            for s in w['segs']:
                for b in solid:
                    x0, y0, x1, y1 = b['box']
                    if abs(s[1] - s[3]) <= T['axis']:
                        y = s[1]
                        ov = min(max(s[0], s[2]), x1) - max(min(s[0], s[2]), x0)
                        for e in (y0, y1):
                            if T['on_line'] < abs(y - e) < g and ov > run:
                                add('WIR-08', [w['id'], b['id']], (max(min(s[0], s[2]), x0), min(y, e) - .02,
                                                                    min(max(s[0], s[2]), x1), max(y, e) + .02),
                                    f'wire runs {abs(y - e):.3f} in from a block edge')
                    elif abs(s[0] - s[2]) <= T['axis']:
                        x = s[0]
                        ov = min(max(s[1], s[3]), y1) - max(min(s[1], s[3]), y0)
                        for e in (x0, x1):
                            if T['on_line'] < abs(x - e) < g and ov > run:
                                add('WIR-08', [w['id'], b['id']], (min(x, e) - .02, max(min(s[1], s[3]), y0),
                                                                    max(x, e) + .02, min(max(s[1], s[3]), y1)),
                                    f'wire runs {abs(x - e):.3f} in from a block edge')

    # WIR-05 junction dot with fewer than three branches; WIR-06 T-joint without a dot
    def branches_at(px, py, tol):
        n = 0
        for w, s in allsegs:
            d, t = pt_seg_dist(px, py, s)
            if d > tol or seg_len(s) < cfg['WIR-10']['min_length']:
                continue
            L = seg_len(s)
            if t * L <= tol or (1 - t) * L <= tol:
                n += 1
            else:
                n += 2
        return n

    filled_dots = [d for d in dots if d['fill'] in ('000000', None) or (d['fill'] and int(d['fill'], 16) < 0x404040)]
    if cfg['WIR-05']['enabled']:
        for d in filled_dots:
            n = branches_at(d['c'][0], d['c'][1], d['r'] + T['on_line'])
            if n < 3:
                c = d['c']
                add('WIR-05', [d['id']], (c[0] - .08, c[1] - .08, c[0] + .08, c[1] + .08),
                    f'junction dot joins {n} branch(es); a dot marks three or more')
    if cfg['WIR-06']['enabled']:
        for w in figwires:
            s0, s1 = w['segs'][0], w['segs'][-1]
            for (x, y) in ((s0[0], s0[1]), (s1[2], s1[3])):
                if any(math.hypot(x - d['c'][0], y - d['c'][1]) <= d['r'] + T['attach'] for d in dots):
                    continue
                for w2, s in allsegs:
                    if w2 is w or seg_len(s) < 0.02:
                        continue
                    dd, t = pt_seg_dist(x, y, s)
                    L = seg_len(s)
                    if dd <= T['on_line'] and T['attach'] < t * L < L - T['attach']:
                        if near_block_edge(x, y, T['attach']) or arrow_at(x, y, T['attach']):
                            continue
                        add('WIR-06', [w['id'], w2['id']], (x - .08, y - .08, x + .08, y + .08),
                            'wire ends on another wire with no junction dot (joined or crossing is unclear)')
                        break

    # arrowheads
    for a, tip, mid, hl in agl:
        # ARR-04 arrowhead attached to no wire
        att = None
        for w in figwires:
            s0, s1 = w['segs'][0], w['segs'][-1]
            for s, (x, y) in ((s0, (s0[0], s0[1])), (s1, (s1[2], s1[3]))):
                if math.hypot(x - mid[0], y - mid[1]) <= T['attach'] + hl or math.hypot(x - tip[0], y - tip[1]) <= T['attach']:
                    att = (w, s)
        if att is None:
            if cfg['ARR-04']['enabled']:
                add('ARR-04', [a['id']], bbox(a['pts']), 'arrowhead is not attached to a wire')
        else:
            w, s = att
            shaft = seg_len(s)
            # the drawn shaft may stop at the arrow base or run to the tip
            shaft_visible = max(0.0, shaft - (hl if pt_seg_dist(tip[0], tip[1], s)[0] < T['attach'] else 0))
            need = max(cfg['ARR-01']['min_shaft'], cfg['ARR-01']['head_ratio'] * hl)
            if cfg['ARR-01']['enabled'] and shaft_visible < need and len(w['segs']) == 1:
                add('ARR-01', [a['id'], w['id']], bbox(a['pts'] + [(s[0], s[1]), (s[2], s[3])]),
                    f'arrow shaft {shaft_visible:.3f} in, needs {need:.3f} in')
        # ARR-02 tip must land on a block edge, wire, label or dot
        if cfg['ARR-02']['enabled']:
            on = near_block_edge(tip[0], tip[1], T['attach']) or near_label(tip[0], tip[1], T['attach_label']) \
                or near_region(tip[0], tip[1], T['attach']) \
                or near_wire(tip[0], tip[1], T['attach'], att[0] if att else None)
            deep = None
            for b in solid:
                if point_in_poly(tip[0], tip[1], b['poly']) and poly_dist(tip[0], tip[1], b['poly']) > T['attach']:
                    deep = b
            if deep is not None:
                add('ARR-02', [a['id'], deep['id']], bbox(a['pts']), 'arrow tip goes inside the block')
            elif not on:
                add('ARR-02', [a['id']], bbox(a['pts']), 'arrow tip stops short of any target')
        # ARR-03 tip on a dot
        if cfg['ARR-03']['enabled']:
            for d in dots:
                if math.hypot(tip[0] - d['c'][0], tip[1] - d['c'][1]) <= d['r'] + T['on_line']:
                    add('ARR-03', [a['id'], d['id']], bbox(a['pts']), 'arrowhead overlaps a junction dot')

    # BOX-01 block overlap and touching blocks
    if cfg['BOX-01']['enabled']:
        for i in range(len(solid)):
            for j in range(i + 1, len(solid)):
                a, b = solid[i], solid[j]
                w, h = rect_overlap(a['box'], b['box'])
                if w > T['on_line'] and h > T['on_line']:
                    small = min((a['box'][2] - a['box'][0]) * (a['box'][3] - a['box'][1]),
                                (b['box'][2] - b['box'][0]) * (b['box'][3] - b['box'][1]))
                    if small > 0 and w * h / small > 0.8:
                        continue   # one element drawn on top of the other (card and its text, highlight)
                    add('BOX-01', [a['id'], b['id']], (max(a['box'][0], b['box'][0]), max(a['box'][1], b['box'][1]),
                                                       min(a['box'][2], b['box'][2]), min(a['box'][3], b['box'][3])),
                        'blocks overlap')
                elif (w > -cfg['BOX-01']['min_gap'] and h > T['on_line']) or (h > -cfg['BOX-01']['min_gap'] and w > T['on_line']):
                    gap = -max(w, h) if (w < 0 or h < 0) else 0
                    if 0 < gap < cfg['BOX-01']['min_gap']:
                        add('BOX-01', [a['id'], b['id']], (min(a['box'][0], b['box'][0]), min(a['box'][1], b['box'][1]),
                                                           max(a['box'][2], b['box'][2]), max(a['box'][3], b['box'][3])),
                            f'blocks only {gap:.3f} in apart')

    # LBL-01 text on text
    if cfg['LBL-01']['enabled']:
        mo = cfg['LBL-01']['min_overlap']
        for i in range(len(labels)):
            for j in range(i + 1, len(labels)):
                w, h = rect_overlap(labels[i]['box'], labels[j]['box'])
                if w > mo and h > mo:
                    A, B = labels[i]['box'], labels[j]['box']
                    add('LBL-01', [labels[i]['id'], labels[j]['id']],
                        (min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])),
                        f'text "{labels[i]["text"][:30]}" overlaps text "{labels[j]["text"][:30]}"')

    # LBL-02 wire through text, LBL-07 text on a rule line
    m = cfg['LBL-02']['margin']
    for L in labels:
        r = shrink(L['box'], m)
        if r[2] <= r[0] or r[3] <= r[1]:
            continue
        for w in figwires:
            if cfg['LBL-02']['enabled'] and any(clip_len_in_rect(s, r) > 0 for s in w['segs']):
                add('LBL-02', [w['id'], L['id']], L['box'], f'wire crosses text "{L["text"][:40]}"')
        for w in rules:
            if cfg['LBL-07']['enabled'] and any(clip_len_in_rect(s, r) > 0 for s in w['segs']):
                add('LBL-07', [w['id'], L['id']], L['box'], f'rule line crosses text "{L["text"][:40]}"')
        for a, tip, mid, hl in agl:
            ab = bbox(a['pts'])
            ww, hh = rect_overlap(ab, r)
            if cfg['LBL-02']['enabled'] and ww > 0 and hh > 0:
                add('LBL-02', [a['id'], L['id']], L['box'], f'arrowhead covers text "{L["text"][:40]}"')

    # LBL-03 text across a block edge
    if cfg['LBL-03']['enabled']:
        mo = cfg['LBL-03']['min_outside']
        for L in labels:
            for b in blocks:
                w, h = rect_overlap(L['box'], b['box'])
                if w <= mo or h <= mo:
                    continue
                inside = contains(b['box'], L['box'], mo)
                if inside:
                    continue
                if contains(L['box'], b['box'], mo):
                    continue
                add('LBL-03', [L['id'], b['id']], L['box'], f'text "{L["text"][:40]}" crosses a block edge')

    # LBL-08 drawing outside the page
    if cfg['LBL-08']['enabled']:
        items = [(b['id'], b['box']) for b in blocks] + [(L['id'], L['box']) for L in labels] + \
                [(w['id'], bbox([(s[0], s[1]) for s in w['segs']] + [(s[2], s[3]) for s in w['segs']])) for w in wires]
        for sid, r in items:
            if r[0] < -1e-3 or r[1] < -1e-3 or r[2] > W + 1e-3 or r[3] > H + 1e-3:
                add('LBL-08', [sid], r, 'drawing element extends beyond the page')
    return F, {'wires': len(figwires), 'rules': len(rules), 'arrows': len(arrows), 'blocks': len(solid),
               'containers': len(blocks) - len(solid), 'dots': len(dots), 'labels': len(labels),
               'zero_length_artifacts': len(artifacts)}


# ------------------------------------------------------------------ commands
def load_cfg(path):
    if not os.path.exists(path):
        fail(f'rule file not found: {path}')
    return json.load(open(path, encoding='utf-8'))


def parse_pages(spec, n):
    if not spec:
        return list(range(1, n + 1))
    out = []
    for part in spec.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    bad = [p for p in out if not 1 <= p <= n]
    if bad:
        fail(f'pages out of range 1-{n}: {bad}')
    return out


def run_check(pptx, cfg, pages=None):
    if not os.path.exists(pptx):
        fail(f'input not found: {pptx}')
    try:
        z = zipfile.ZipFile(pptx)
        order, (W, H) = slide_order(z)
    except Exception as e:
        fail(f'cannot read {pptx}: {e}')
    findings, stats = [], {}
    for pno in parse_pages(pages, len(order)):
        xml = z.read(order[pno - 1]).decode('utf-8')
        tree = re.search(r'<p:spTree>(.*)</p:spTree>', xml, re.S)
        if not tree:
            fail(f'page {pno}: no shape tree')
        page = read_page(list(iter_shapes(tree.group(1))), W, H, cfg)
        f, st = check_page(page, cfg, pno)
        findings += f
        stats[pno] = st
    return findings, stats, (W, H), len(order)


def cmd_check(a):
    cfg = load_cfg(a.rules)
    findings, stats, size, n = run_check(a.pptx, cfg, a.pages)
    by_rule = Counter(f['rule'] for f in findings)
    by_page = Counter(f['page'] for f in findings)
    res = {'input': os.path.abspath(a.pptx), 'pages_in_book': n, 'pages_checked': len(stats),
           'page_size_in': size, 'rule_file': os.path.abspath(a.rules),
           'summary': dict(sorted(by_rule.items())), 'pages_with_findings': len(by_page),
           'stats': stats, 'findings': findings}
    json.dump(res, open(a.out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    tot = Counter()
    for s in stats.values():
        tot.update(s)
    print(f'checked {len(stats)} of {n} pages; shapes {dict(tot)}')
    for r, c in sorted(by_rule.items()):
        print(f'  {r}: {c}')
    print(f'{"PASS" if not findings else "FAIL"}  {len(findings)} findings on {len(by_page)} pages -> {a.out}')
    return 1 if findings else 0


def cmd_crops(a):
    """Render each finding's region from the book PDF with the region outlined, for review by eye."""
    import subprocess
    import tempfile
    from PIL import Image, ImageDraw
    for p in (a.pdf, a.results):
        if not os.path.exists(p):
            fail(f'input not found: {p}')
    R = json.load(open(a.results, encoding='utf-8'))
    W, H = R['page_size_in']
    info = subprocess.run(['pdfinfo', a.pdf], capture_output=True, text=True)
    m = re.search(r'^Pages:\s+(\d+)', info.stdout, re.M)
    if info.returncode != 0 or not m:
        fail(f'cannot read PDF: {a.pdf}')
    npdf, nbook = int(m.group(1)), R.get('pages_in_book')
    if nbook and npdf != nbook:
        fail(f'page count mismatch: PDF has {npdf} pages, manuscript has {nbook}. '
             'Use the PDF exported from the same manuscript.')
    os.makedirs(a.out, exist_ok=True)
    byp = defaultdict(list)
    for i, f in enumerate(R['findings']):
        byp[f['page']].append((i, f))
    made = 0
    with tempfile.TemporaryDirectory() as t:
        for pno, items in sorted(byp.items()):
            subprocess.run(['pdftoppm', '-r', str(a.dpi), '-png', '-f', str(pno), '-l', str(pno),
                            '-singlefile', a.pdf, f'{t}/p'], check=True)
            im = Image.open(f'{t}/p.png').convert('RGB')
            k = im.size[0] / W
            for i, f in items:
                x0, y0, x1, y1 = f['box']
                pad = 0.35
                c = im.crop((max(0, int((x0 - pad) * k)), max(0, int((y0 - pad) * k)),
                             min(im.size[0], int((x1 + pad) * k)), min(im.size[1], int((y1 + pad) * k)))).copy()
                d = ImageDraw.Draw(c)
                ox, oy = max(0, int((x0 - pad) * k)), max(0, int((y0 - pad) * k))
                d.rectangle([int(x0 * k) - ox - 3, int(y0 * k) - oy - 3, int(x1 * k) - ox + 3, int(y1 * k) - oy + 3],
                            outline=(30, 90, 200), width=3)
                c.save(f'{a.out}/p{pno:03d}_{i:04d}_{f["rule"]}.png')
                made += 1
    if made != len(R['findings']):
        fail(f'{made} crops for {len(R["findings"])} findings')
    print(f'PASS  {made} crops -> {a.out}')
    return 0


# ------------------------------------------------------------------ selftest
def build_case(path, faults):
    """Synthetic one-page PPTX. faults: set of rule ids to inject (empty = clean drawing)."""
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    prs = Presentation()
    prs.slide_width = prs.slide_height = Inches(8.5)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    sh = s.shapes

    def box(x, y, w, h, label=None):
        b = sh.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
        b.fill.background()
        b.line.color.rgb = RGBColor(0, 0, 0)
        b.line.width = Pt(1)
        if label:
            tb = sh.add_textbox(Inches(x), Inches(y + h / 2 - 0.08), Inches(w), Inches(0.16))
            tf = tb.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.word_wrap = False
            tf.text = label
            tf.paragraphs[0].alignment = 2
            tf.paragraphs[0].runs[0].font.size = Pt(9)
            tf.paragraphs[0].runs[0].font.name = 'Liberation Sans'
        return b

    def wire(pts):
        f = sh.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
        f.add_line_segments([(Inches(x), Inches(y)) for x, y in pts[1:]], close=False)
        w = f.convert_to_shape()
        w.fill.background()
        w.line.color.rgb = RGBColor(0, 0, 0)
        w.line.width = Pt(1)
        return w

    def head(tip, direction='r', L=0.08, Wd=0.06):
        x, y = tip
        pts = {'r': [(x, y), (x - L, y - Wd / 2), (x - L, y + Wd / 2)],
               'l': [(x, y), (x + L, y - Wd / 2), (x + L, y + Wd / 2)],
               'd': [(x, y), (x - Wd / 2, y - L), (x + Wd / 2, y - L)]}[direction]
        f = sh.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
        f.add_line_segments([(Inches(px), Inches(py)) for px, py in pts[1:]], close=True)
        a = f.convert_to_shape()
        a.fill.solid()
        a.fill.fore_color.rgb = RGBColor(0, 0, 0)
        a.line.fill.background()

    def label(x, y, w, text):
        tb = sh.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.16))
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = False
        tf.text = text
        tf.paragraphs[0].runs[0].font.size = Pt(9)
        tf.paragraphs[0].runs[0].font.name = 'Liberation Sans'

    def dot(x, y, r=0.03):
        d = sh.add_shape(9, Inches(x - r), Inches(y - r), Inches(2 * r), Inches(2 * r))
        d.fill.solid()
        d.fill.fore_color.rgb = RGBColor(0, 0, 0)
        d.line.fill.background()

    # clean drawing: A -> B with a branch (dot) down to C, labels above wires
    box(1.0, 1.0, 1.2, 0.6, 'Block A')
    box(4.0, 1.0, 1.2, 0.6, 'Block B')
    box(4.0, 2.4, 1.2, 0.6, 'Block C')
    wire([(2.2, 1.3), (4.0, 1.3)])
    head((4.0, 1.3), 'r')
    label(2.5, 1.08, 1.0, 'data_out [7:0]')
    wire([(3.2, 1.3), (3.2, 2.7), (4.0, 2.7)])
    head((4.0, 2.7), 'r')
    dot(3.2, 1.3)
    label(0.8, 1.93, 0.6, 'clk')
    wire([(0.8, 2.1), (1.6, 2.1), (1.6, 1.6)])
    # inject faults
    if 'WIR-01' in faults:
        wire([(1.0, 4.0), (2.0, 4.6)])
        box(2.0, 4.4, 0.8, 0.4)
        box(0.2, 3.8, 0.8, 0.4)
    if 'WIR-02' in faults:
        box(1.0, 5.5, 1.0, 0.5)
        wire([(2.0, 5.75), (3.0, 5.75)])
    if 'WIR-07' in faults:
        box(5.5, 4.0, 1.0, 0.8)
        box(4.2, 4.2, 0.6, 0.4)
        wire([(4.8, 4.4), (7.0, 4.4)])
        box(7.0, 4.2, 0.6, 0.4)
    if 'WIR-09' in faults:
        box(0.5, 7.0, 0.6, 0.5)
        box(3.5, 7.0, 0.6, 0.5)
        wire([(1.1, 7.25), (3.5, 7.25)])
        box(1.4, 6.6, 0.4, 0.4)
        box(2.6, 7.5, 0.4, 0.3)
        wire([(1.6, 7.0), (1.6, 7.25), (2.8, 7.25), (2.8, 7.5)])
    if 'WIR-05' in faults:
        box(5.0, 6.0, 0.6, 0.4)
        box(6.5, 6.6, 0.6, 0.4)
        wire([(5.6, 6.2), (6.0, 6.2), (6.0, 6.8), (6.5, 6.8)])
        dot(6.0, 6.2)
    if 'ARR-01' in faults:
        box(5.0, 7.4, 0.6, 0.4)
        box(5.68, 7.4, 0.6, 0.4)
        wire([(5.6, 7.6), (5.68, 7.6)])
        head((5.68, 7.6), 'r')
    if 'ARR-02' in faults:
        box(2.5, 3.2, 0.6, 0.4)
        box(3.8, 3.2, 0.6, 0.4)
        wire([(3.1, 3.4), (3.6, 3.4)])
        head((3.6, 3.4), 'r')
    if 'BOX-01' in faults:
        box(6.0, 0.4, 0.8, 0.5)
        box(6.5, 0.6, 0.8, 0.5)
    if 'LBL-01' in faults:
        label(6.0, 1.6, 1.2, 'rom_addr [13:0]')
        label(6.3, 1.62, 1.2, 'rom_rd_en')
    if 'LBL-02' in faults:
        box(6.0, 2.4, 0.5, 0.4)
        box(7.5, 2.4, 0.5, 0.4)
        wire([(6.5, 2.6), (7.5, 2.6)])
        head((7.5, 2.6), 'r')
        label(6.7, 2.53, 0.6, 'valid')
    prs.save(path)


def cmd_selftest(a):
    import tempfile
    cfg = load_cfg(a.rules)
    cases = ['WIR-01', 'WIR-02', 'WIR-07', 'WIR-09', 'WIR-05', 'ARR-01', 'ARR-02', 'BOX-01', 'LBL-01', 'LBL-02']
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        build_case(f'{t}/clean.pptx', set())
        f, _, _, _ = run_check(f'{t}/clean.pptx', cfg)
        ok = not f
        print(f'{"PASS" if ok else "FAIL"}  clean drawing gives no finding' +
              ('' if ok else ': ' + '; '.join(f'{x["rule"]} {x["detail"]}' for x in f)))
        bad += not ok
        for r in cases:
            build_case(f'{t}/{r}.pptx', {r})
            f, _, _, _ = run_check(f'{t}/{r}.pptx', cfg)
            rules = Counter(x['rule'] for x in f)
            ok = rules.get(r, 0) >= 1
            extra = {k: v for k, v in rules.items() if k != r}
            print(f'{"PASS" if ok else "FAIL"}  injected {r}: caught {rules.get(r, 0)}'
                  + (f', other findings {extra}' if extra else ''))
            bad += not ok
        # missing input must fail
        import subprocess
        rc = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'check', f'{t}/none.pptx',
                             '--out', f'{t}/x.json', '--rules', a.rules], capture_output=True).returncode
        ok = rc == 1
        print(f'{"PASS" if ok else "FAIL"}  missing input returns exit code 1')
        bad += not ok
        # a PDF with a different page count must fail, not crop the wrong pages
        from PIL import Image
        Image.new('RGB', (100, 100), 'white').save(f'{t}/one.pdf')
        json.dump({'pages_in_book': 3, 'page_size_in': [10, 7.5], 'findings': []}, open(f'{t}/r.json', 'w'))
        r = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'crops', f'{t}/one.pdf', f'{t}/r.json',
                            '--out', f'{t}/c'], capture_output=True, text=True)
        ok = r.returncode == 1 and 'page count mismatch' in (r.stdout + r.stderr)
        print(f'{"PASS" if ok else "FAIL"}  PDF page count mismatch returns exit code 1')
        bad += not ok
    print('SELFTEST', 'PASS' if not bad else f'FAIL ({bad})')
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('check')
    p.add_argument('pptx')
    p.add_argument('--out', required=True)
    p.add_argument('--pages')
    p.add_argument('--rules', default=DEFAULT_RULES)
    p = sp.add_parser('crops')
    p.add_argument('pdf')
    p.add_argument('results')
    p.add_argument('--out', required=True)
    p.add_argument('--dpi', type=int, default=200)
    p = sp.add_parser('selftest')
    p.add_argument('--rules', default=DEFAULT_RULES)
    a = ap.parse_args()
    sys.exit(globals()['cmd_' + a.cmd](a) or 0)


if __name__ == '__main__':
    main()
