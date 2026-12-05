"""Compare an original and a revised manuscript and write a Word change report.

The report lists what changed on every page and gives an overall summary.

  PPTX: one page per slide. Slides are aligned by content, so inserted and
        deleted slides are reported as such. Compared per slide: title, body
        text, tables, speaker notes, shapes added / removed / moved / resized,
        and pictures replaced.
  DOCX: Word has no fixed pages in the file. Changes are reported per section
        (nearest heading). Give the PDFs exported from both versions with
        --old-pdf / --new-pdf to add the page number of each change.

Commands
  diff OLD NEW --out report.docx [--json changes.json] [--reasons reasons.json]
       [--old-pdf OLD.pdf --new-pdf NEW.pdf] [--title TEXT]
  selftest

reasons.json (optional) explains why pages changed; its text goes into the
report next to the detected changes:
  {"overall": "text", "pages": {"12": "text", ...}}

Exit code: 0 report written, 1 error or failed selftest.
"""
import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

VERSION = '1.0.0'
EMU = 914400
MOVE_TOL_IN = 0.02


def fail(msg):
    print(f'FAIL  {msg}')
    sys.exit(1)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:12]


def norm(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def short(s, n=160):
    s = norm(s)
    return s if len(s) <= n else s[:n - 3] + '...'


# ------------------------------------------------------------------ PPTX
def shape_text(sh):
    out = []
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            t = norm(''.join(r.text for r in p.runs))
            if t:
                out.append(t)
    if getattr(sh, 'has_table', False) and sh.has_table:
        for r in sh.table.rows:
            out.append(' | '.join(norm(c.text) for c in r.cells))
    return out


def walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from walk(sh.shapes)
        else:
            yield sh


def read_pptx(path):
    from pptx import Presentation
    prs = Presentation(path)
    slides = []
    for s in prs.slides:
        title, body, shapes = '', [], {}
        for sh in walk(s.shapes):
            txt = shape_text(sh)
            if sh.is_placeholder and sh.placeholder_format.type in (1, 3) and txt:  # TITLE, CENTER_TITLE
                title = ' '.join(txt)
            else:
                body.extend(txt)
            key = f'{sh.name}#{sh.shape_id}'
            geo = None
            if sh.left is not None and sh.width is not None:
                geo = tuple(round(v / EMU, 3) for v in (sh.left, sh.top, sh.width, sh.height))
            img = None
            if sh.shape_type == 13:
                try:
                    img = hashlib.sha1(sh.image.blob).hexdigest()[:10]
                except Exception:
                    img = None
            shapes[key] = {'name': sh.name, 'geo': geo, 'img': img, 'text': ' / '.join(txt)}
        notes = ''
        if s.has_notes_slide:
            notes = norm(s.notes_slide.notes_text_frame.text)
        slides.append({'title': title, 'body': body, 'notes': notes, 'shapes': shapes})
    return slides


def sig(s):
    return norm(s['title']) + '\n' + '\n'.join(s['body'][:6])


def align(a, b, sigf):
    sm = difflib.SequenceMatcher(None, [sigf(x) for x in a], [sigf(x) for x in b], autojunk=False)
    pairs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            pairs += [(i1 + k, j1 + k) for k in range(i2 - i1)]
        elif op == 'replace':
            n = min(i2 - i1, j2 - j1)
            pairs += [(i1 + k, j1 + k) for k in range(n)]
            pairs += [(i, None) for i in range(i1 + n, i2)]
            pairs += [(None, j) for j in range(j1 + n, j2)]
        elif op == 'delete':
            pairs += [(i, None) for i in range(i1, i2)]
        else:
            pairs += [(None, j) for j in range(j1, j2)]
    return pairs


def pair_block(before, after, key=lambda v: v):
    """Pair items of an unequal replace block by similarity; return (old, new) with None for unpaired."""
    used, pairs = set(), []
    for x in before:
        best, bj = 0.4, None
        for j, y in enumerate(after):
            if j in used:
                continue
            r = difflib.SequenceMatcher(None, key(x), key(y), autojunk=False).ratio()
            if r > best:
                best, bj = r, j
        if bj is None:
            pairs.append((x, None))
        else:
            used.add(bj)
            pairs.append((x, after[bj]))
    pairs += [(None, y) for j, y in enumerate(after) if j not in used]
    return pairs


def text_changes(old, new, kind):
    out = []
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            continue
        for x, y in pair_block(old[i1:i2], new[j1:j2]):
            if x is not None and y is not None:
                out.append({'type': f'{kind} edited', 'before': x, 'after': y})
            elif x is not None:
                out.append({'type': f'{kind} removed', 'before': x, 'after': ''})
            else:
                out.append({'type': f'{kind} added', 'before': '', 'after': y})
    return out


def diff_slide(a, b):
    ch = []
    if norm(a['title']) != norm(b['title']):
        ch.append({'type': 'title edited', 'before': a['title'], 'after': b['title']})
    ch += text_changes(a['body'], b['body'], 'text')
    if a['notes'] != b['notes']:
        if not a['notes']:
            ch.append({'type': 'notes added', 'before': '', 'after': a['notes'] or b['notes']})
        elif not b['notes']:
            ch.append({'type': 'notes removed', 'before': a['notes'], 'after': ''})
        else:
            ch.append({'type': 'notes edited', 'before': a['notes'], 'after': b['notes']})
    sa, sb = a['shapes'], b['shapes']
    for k in sorted(set(sa) - set(sb)):
        ch.append({'type': 'shape removed', 'before': sa[k]['name'] + (f": {sa[k]['text']}" if sa[k]['text'] else ''), 'after': ''})
    for k in sorted(set(sb) - set(sa)):
        ch.append({'type': 'shape added', 'before': '', 'after': sb[k]['name'] + (f": {sb[k]['text']}" if sb[k]['text'] else '')})
    for k in sorted(set(sa) & set(sb)):
        x, y = sa[k], sb[k]
        if x['img'] and y['img'] and x['img'] != y['img']:
            ch.append({'type': 'picture replaced', 'before': x['name'], 'after': y['name']})
        if x['geo'] and y['geo']:
            dpos = max(abs(x['geo'][0] - y['geo'][0]), abs(x['geo'][1] - y['geo'][1]))
            dsz = max(abs(x['geo'][2] - y['geo'][2]), abs(x['geo'][3] - y['geo'][3]))
            fmt = lambda g: f'x {g[0]:.2f}, y {g[1]:.2f}, w {g[2]:.2f}, h {g[3]:.2f} in'
            if dsz > MOVE_TOL_IN:
                ch.append({'type': 'shape resized', 'before': f"{x['name']}: {fmt(x['geo'])}", 'after': fmt(y['geo'])})
            elif dpos > MOVE_TOL_IN:
                ch.append({'type': 'shape moved', 'before': f"{x['name']}: {fmt(x['geo'])}", 'after': fmt(y['geo'])})
    return ch


def diff_pptx(old, new):
    A, B = read_pptx(old), read_pptx(new)
    units = []
    for i, j in align(A, B, sig):
        if j is None:
            units.append({'unit': f'old slide {i + 1}', 'page': f'old {i + 1}', 'section': A[i]['title'], 'status': 'slide removed',
                          'changes': [{'type': 'slide removed', 'before': A[i]['title'] or sig(A[i]), 'after': ''}]})
        elif i is None:
            units.append({'unit': f'slide {j + 1}', 'page': j + 1, 'section': B[j]['title'], 'status': 'slide added',
                          'changes': [{'type': 'slide added', 'before': '', 'after': B[j]['title'] or sig(B[j])}]})
        else:
            ch = diff_slide(A[i], B[j])
            label = f'slide {j + 1}' + (f' (was {i + 1})' if i != j else '')
            units.append({'unit': label, 'page': j + 1 if i == j else f'{j + 1} (was {i + 1})', 'section': B[j]['title'],
                          'status': 'changed' if ch else 'unchanged', 'changes': ch})
    return {'kind': 'pptx', 'pages_old': len(A), 'pages_new': len(B), 'units': units}


# ------------------------------------------------------------------ DOCX
def read_docx(path):
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(path)
    items, path, near = [], {}, ''
    section = '(before first heading)'
    for el in d.element.body.iterchildren():
        tag = el.tag.split('}')[1]
        if tag == 'p':
            p = Paragraph(el, d)
            t = norm(p.text)
            style = p.style.name if p.style is not None else ''
            m = re.match(r'heading\s*(\d)', style.lower())
            if m and t:
                lvl = int(m.group(1))
                if lvl <= 3:
                    path = {k: v for k, v in path.items() if k < lvl}
                    path[lvl] = t
                    near = ''
                else:
                    near = short(t, 40)
                section = ' > '.join(short(path[k], 60) for k in sorted(path)) or '(before first heading)'
                if near:
                    section += f'  (near {near})'
            if t:
                items.append((section, t))
            elif el.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):
                blip = el.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')[0]
                rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                try:
                    h = hashlib.sha1(d.part.related_parts[rid].blob).hexdigest()[:10]
                except Exception:
                    h = '?'
                items.append((section, f'[picture {h}]'))
        elif tag == 'tbl':
            tb = Table(el, d)
            for r in tb.rows:
                items.append((section, '[table] ' + ' | '.join(norm(c.text) for c in r.cells)))
    return items


def pdf_pages(path):
    n = subprocess.run(['pdfinfo', path], capture_output=True, text=True)
    m = re.search(r'^Pages:\s+(\d+)', n.stdout, re.M)
    if n.returncode or not m:
        fail(f'cannot read PDF: {path}')
    out = []
    for p in range(1, int(m.group(1)) + 1):
        t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', path, '-'],
                           capture_output=True, text=True).stdout
        out.append(re.sub(r'[^a-z0-9]', '', t.lower()))
    return out


def find_page(pages, text):
    key = re.sub(r'[^a-z0-9]', '', text.lower())
    if text.startswith('[') or len(key) < 8:
        return None
    for n in (60, 30, 15):
        k = key[:n]
        if len(k) < 8:
            continue
        hits = [i + 1 for i, t in enumerate(pages) if k in t]
        if hits:
            return hits[0]
    return None


def diff_docx(old, new, old_pdf=None, new_pdf=None):
    A, B = read_docx(old), read_docx(new)
    po = pdf_pages(old_pdf) if old_pdf else None
    pn = pdf_pages(new_pdf) if new_pdf else None
    raw = []
    sm = difflib.SequenceMatcher(None, [t for _, t in A], [t for _, t in B], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            continue
        for x, y in pair_block(A[i1:i2], B[j1:j2], key=lambda v: v[1]):
            # keep the item index: a picture or short item takes the page of the text before it
            xi = ('A', A.index(x, i1)) if x is not None else None
            yi = ('B', B.index(y, j1)) if y is not None else None
            if x is not None and y is not None:
                raw.append((y[0], 'text edited', x[1], y[1], xi, yi))
            elif x is not None:
                raw.append((x[0], 'text removed', x[1], '', xi, None))
            else:
                raw.append((y[0], 'text added', '', y[1], None, yi))
    for n, c in enumerate(raw):
        if c[2].startswith('[picture') or c[3].startswith('[picture'):
            raw[n] = (c[0], c[1].replace('text', 'picture').replace('edited', 'replaced')) + c[2:]
        elif c[2].startswith('[table]') or c[3].startswith('[table]'):
            raw[n] = (c[0], c[1].replace('text', 'table row')) + c[2:]

    def page_at(seq, pages, idx):
        if seq[idx][1].startswith('[picture'):
            # a picture sits with the caption or text that follows it
            for k in range(idx + 1, min(len(seq), idx + 4)):
                pg = find_page(pages, seq[k][1])
                if pg:
                    return pg
        for k in range(idx, max(-1, idx - 40), -1):
            pg = find_page(pages, seq[k][1])
            if pg:
                return pg
        return None
    def caption(seq, idx):
        nxt = seq[idx + 1][1] if idx + 1 < len(seq) else ''
        m = re.match(r'\[(Figure|Fig\.|Table)\s*[\w.-]+\]', nxt)
        return f' {m.group(0)}' if m else ''
    units, order = {}, []
    for n, (sec, typ, x, y, xi, yi) in enumerate(raw):
        if typ.startswith('picture'):
            x = x + caption(A, xi[1]) if xi else x
            y = y + caption(B, yi[1]) if yi else y
        page = None
        if pn and yi:
            page = page_at(B, pn, yi[1])
        if page is None and po and xi:
            p = page_at(A, po, xi[1])
            page = f'old {p}' if p else None
        key = (page if pn else None, sec)
        if key not in units:
            units[key] = []
            order.append(key)
        units[key].append({'type': typ, 'before': x, 'after': y})
    out = []
    for k in order:
        page, sec = k
        out.append({'unit': (f'page {page} - ' if page else '') + sec, 'page': page, 'section': sec,
                    'status': 'changed', 'changes': units[k]})
    if pn:
        out.sort(key=lambda u: (u['page'] if isinstance(u['page'], int) else 10 ** 6))
    return {'kind': 'docx', 'pages_old': len(po) if po else None, 'pages_new': len(pn) if pn else None,
            'paragraphs_old': len(A), 'paragraphs_new': len(B), 'units': out}


# ------------------------------------------------------------------ report
def write_report(res, a, path):
    import docx
    from docx.enum.section import WD_ORIENT
    from docx.shared import Pt, RGBColor, Inches
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    reasons = {'overall': '', 'pages': {}}
    if a.reasons:
        reasons.update(json.load(open(a.reasons, encoding='utf-8')))
    d = docx.Document()
    sec = d.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Inches(11), Inches(8.5)
    for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(sec, m, Inches(0.7))
    st = d.styles['Normal']
    st.font.name, st.font.size = 'Calibri', Pt(10)

    def shade(cell, hexcolor):
        tcPr = cell._tc.get_or_add_tcPr()
        s = OxmlElement('w:shd')
        s.set(qn('w:val'), 'clear')
        s.set(qn('w:fill'), hexcolor)
        tcPr.append(s)

    def table(headers, rows, widths):
        t = d.add_table(rows=1, cols=len(headers))
        t.style = 'Table Grid'
        t.autofit = False
        tblPr = t._tbl.tblPr
        lay = OxmlElement('w:tblLayout')
        lay.set(qn('w:type'), 'fixed')
        tblPr.append(lay)
        for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths):
            gc.set(qn('w:w'), str(int(w * 1440)))
        for c, h in zip(t.rows[0].cells, headers):
            c.text = h
            c.paragraphs[0].runs[0].bold = True
            shade(c, 'DCE6F1')
        for r in rows:
            cells = t.add_row().cells
            for c, v in zip(cells, r):
                c.text = str(v)
        for row in t.rows:
            for c, w in zip(row.cells, widths):
                c.width = Inches(w)
        return t

    def word_diff(pb, pa, before, after):
        # removed words: struck through in Before; added words: bold in After
        grey = RGBColor(0x59, 0x59, 0x59)
        wb, wa = before.split(' ') if before else [], after.split(' ') if after else []
        if not (wb and wa):
            if before:
                pb.add_run(short(before, 1200)).font.color.rgb = grey
            if after:
                pa.add_run(short(after, 1200))
            return
        sm = difflib.SequenceMatcher(None, wb, wa, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if i2 > i1:
                r = pb.add_run(' '.join(wb[i1:i2]) + ' ')
                r.font.color.rgb = grey
                r.font.strike = op != 'equal'
            if j2 > j1:
                r = pa.add_run(' '.join(wa[j1:j2]) + ' ')
                r.bold = op != 'equal'

    units = res['units']
    changed = [u for u in units if u['status'] != 'unchanged']
    d.add_heading(a.title or 'Change Report', 0)
    table(['Item', 'Value'], [
        ['Original', f'{os.path.basename(a.old)}  (sha256 {sha(a.old)})'],
        ['Revised', f'{os.path.basename(a.new)}  (sha256 {sha(a.new)})'],
        ['Pages', f"{res['pages_old'] if res['pages_old'] is not None else '-'} -> "
                  f"{res['pages_new'] if res['pages_new'] is not None else '-'}"
                  + ('' if res['kind'] == 'pptx' or a.new_pdf else '  (no PDF given: grouped by section)')],
        ['Generated', datetime.datetime.now().strftime('%Y-%m-%d %H:%M') + f'  (change_report {VERSION})'],
    ], [1.6, 8.0])
    d.add_paragraph('In the tables below, removed words are struck through in Before and added words are bold in After.')

    d.add_heading('1. Overall changes', 1)
    if reasons.get('overall'):
        d.add_paragraph(reasons['overall'])
    counts = {}
    for u in changed:
        for c in u['changes']:
            counts[c['type']] = counts.get(c['type'], 0) + 1
    label = 'Pages changed' if res['kind'] == 'pptx' or a.new_pdf else 'Sections changed'
    d.add_paragraph(f'{label}: {len(changed)}' + (f' of {len(units)}' if res['kind'] == 'pptx' else '')
                    + f'.  Total changes: {sum(counts.values())}.')
    if counts:
        table(['Change type', 'Count'], sorted(counts.items(), key=lambda x: -x[1]), [3.0, 1.0])
    else:
        d.add_paragraph('No differences found.')
    if changed:
        d.add_paragraph()
        rows = []
        for u in changed:
            kinds = sorted({c['type'] for c in u['changes']})
            why = reasons['pages'].get(str(u['page']), '') if u['page'] is not None else ''
            rows.append([u['page'] if u['page'] is not None else '-', short(u['section'], 120), len(u['changes']),
                         ', '.join(kinds), why])
        table(['Page', 'Slide title / section', 'Changes', 'What changed', 'Reason'], rows, [0.8, 3.4, 0.8, 2.2, 2.4])

    d.add_heading('2. Changes by page', 1)
    for u in changed:
        d.add_heading((f"Page {u['page']}: " if u['page'] is not None else '') + short(u['section'], 140), 2)
        why = reasons['pages'].get(str(u['page']), '') if u['page'] is not None else ''
        if why:
            d.add_paragraph('Reason: ' + why)
        t = table(['Type', 'Before', 'After'], [[c['type'], '', ''] for c in u['changes']], [1.3, 4.15, 4.15])
        for row, c in zip(t.rows[1:], u['changes']):
            word_diff(row.cells[1].paragraphs[0], row.cells[2].paragraphs[0], c['before'], c['after'])
    if not changed:
        d.add_paragraph('No page has changed.')
    d.save(path)


def cmd_diff(a):
    for p in (a.old, a.new) + tuple(x for x in (a.old_pdf, a.new_pdf, a.reasons) if x):
        if not os.path.exists(p):
            fail(f'input not found: {p}')
    eo, en = os.path.splitext(a.old)[1].lower(), os.path.splitext(a.new)[1].lower()
    if eo != en or eo not in ('.pptx', '.docx'):
        fail('both files must be .pptx or both .docx')
    res = diff_pptx(a.old, a.new) if eo == '.pptx' else diff_docx(a.old, a.new, a.old_pdf, a.new_pdf)
    write_report(res, a, a.out)
    if a.json:
        json.dump(res, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ch = [u for u in res['units'] if u['status'] != 'unchanged']
    print(f'PASS  {len(ch)} changed pages/sections, {sum(len(u["changes"]) for u in ch)} changes -> {a.out}')
    return 0


# ------------------------------------------------------------------ selftest
def cmd_selftest(a):
    import tempfile
    from pptx import Presentation
    from pptx.util import Inches
    import docx
    bad = 0

    def check(ok, msg):
        nonlocal bad
        print(f'{"PASS" if ok else "FAIL"}  {msg}')
        bad += not ok

    with tempfile.TemporaryDirectory() as t:
        def deck(path, variant):
            prs = Presentation()
            titles = ['Overview', 'Datapath', 'Control', 'Summary']
            if variant:
                titles.insert(2, 'Hazards')
            for ti in titles:
                s = prs.slides.add_slide(prs.slide_layouts[1])
                s.shapes.title.text = ti
                body = s.placeholders[1].text_frame
                body.text = f'{ti} body line'
                if ti == 'Datapath':
                    body.text = 'ALU result goes to the register file' if not variant else 'ALU result is written to the register file'
                    s.notes_slide.notes_text_frame.text = 'old note' if not variant else 'new note'
                    tb = s.shapes.add_textbox(Inches(1 if not variant else 2), Inches(5), Inches(2), Inches(0.5))
                    tb.name = 'Label PC'
                    tb.text_frame.text = 'PC'
                if ti == 'Summary' and not variant:
                    s.shapes.add_textbox(Inches(1), Inches(5), Inches(2), Inches(0.5)).text_frame.text = 'to be removed'
            prs.save(path)
        deck(f'{t}/a.pptx', False)
        deck(f'{t}/b.pptx', True)
        r = diff_pptx(f'{t}/a.pptx', f'{t}/b.pptx')
        by = {u['unit']: u for u in r['units']}
        check(r['pages_old'] == 4 and r['pages_new'] == 5, 'slide counts 4 -> 5')
        check(by.get('slide 3', {}).get('status') == 'slide added', 'inserted slide reported as added, not as edits')
        dp = {c['type'] for c in by.get('slide 2', {}).get('changes', [])}
        check({'text edited', 'notes edited', 'shape moved'} <= dp, f'slide 2 text, notes and moved shape found ({sorted(dp)})')
        check(by.get('slide 4 (was 3)', {}).get('status') == 'unchanged', 'shifted unchanged slide reported unchanged')
        sm = {c['type'] for c in by.get('slide 5 (was 4)', {}).get('changes', [])}
        check('shape removed' in sm, 'removed shape on last slide found')

        def doc(path, variant):
            d = docx.Document()
            d.add_heading('1. Introduction', 1)
            d.add_paragraph('The processor fetches one instruction per cycle from instruction memory.')
            d.add_paragraph('This color scheme is used in every figure.' if not variant else 'This color scheme is used in all figures.')
            d.add_heading('2. Datapath', 1)
            d.add_paragraph('The ALU computes the effective address for loads and stores.')
            if variant:
                d.add_paragraph('Branch targets are computed by a separate adder.')
            tb = d.add_table(rows=1, cols=2)
            tb.rows[0].cells[0].text, tb.rows[0].cells[1].text = 'ADD', ('R-type' if not variant else 'R-format')
            d.save(path)
        doc(f'{t}/a.docx', False)
        doc(f'{t}/b.docx', True)
        r = diff_docx(f'{t}/a.docx', f'{t}/b.docx')
        types = {(u['unit'], c['type']) for u in r['units'] for c in u['changes']}
        check(('1. Introduction', 'text edited') in types, 'DOCX edited sentence found in its section')
        check(('2. Datapath', 'text added') in types, 'DOCX added paragraph found in its section')
        check(('2. Datapath', 'table row edited') in types, 'DOCX table row change found')

        class A:
            pass
        x = A()
        x.old, x.new, x.out, x.json, x.title = f'{t}/a.pptx', f'{t}/b.pptx', f'{t}/r.docx', None, 'Selftest'
        x.reasons, x.old_pdf, x.new_pdf = f'{t}/why.json', None, None
        json.dump({'overall': 'Hazard slide added.', 'pages': {'2': 'Reader feedback.'}}, open(x.reasons, 'w'))
        write_report(diff_pptx(x.old, x.new), x, x.out)
        rep = docx.Document(x.out)
        alltext = '\n'.join(p.text for p in rep.paragraphs) + '\n'.join(
            c.text for tb in rep.tables for row in tb.rows for c in row.cells)
        check('Changes by page' in alltext and 'Reader feedback.' in alltext and 'slide added' in alltext,
              'Word report has overall summary, per-page tables and reasons')
        runs = [r for tb in rep.tables for row in tb.rows for c in row.cells for pp in c.paragraphs for r in pp.runs]
        check(any(r.font.strike for r in runs) and any(r.bold and r.text.strip() == 'is written' for r in runs),
              'edited words are struck through (before) and bold (after)')
        rc = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'diff', f'{t}/none.pptx', x.new,
                             '--out', f'{t}/z.docx'], capture_output=True).returncode
        check(rc == 1, 'missing input returns exit code 1')
        rc = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'diff', x.old, f'{t}/b.docx',
                             '--out', f'{t}/z.docx'], capture_output=True).returncode
        check(rc == 1, 'mixed file types return exit code 1')
    print('SELFTEST', 'PASS' if not bad else f'FAIL ({bad})')
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('diff')
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('--out', required=True)
    p.add_argument('--json')
    p.add_argument('--reasons')
    p.add_argument('--old-pdf')
    p.add_argument('--new-pdf')
    p.add_argument('--title')
    sp.add_parser('selftest')
    a = ap.parse_args()
    if a.cmd == 'diff' and bool(a.old_pdf) != bool(a.new_pdf):
        fail('give both --old-pdf and --new-pdf, or neither')
    return cmd_diff(a) if a.cmd == 'diff' else cmd_selftest(a)


if __name__ == '__main__':
    sys.exit(main())
