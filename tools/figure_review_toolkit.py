#!/usr/bin/env python3
"""figure_review_toolkit.py - evidence preparation for page-by-page figure review of slide textbooks.

The final judgement (wiring, arrow direction, MUX data/select inputs, junction dots, waveform values)
is made by a human or model looking at the images. This toolkit prepares the evidence and runs the
checks that can be automated, so that no page is skipped and every finding is recorded.

Subcommands
  render    PDF -> one JPG per page + 2x2 labelled contact sheets (full-page visual pass)
  zoom      crop a region of one page at high resolution (figures, code, waveforms)
  refcheck  cross-page references "Wnn-p" in range and own footer id present (PPTX text)
  codecheck OCR the numbered code listing on a page and compare each line with the source file
  pixdiff   page-by-page pixel difference of two PDFs (only the intended pages may change)
  compare   Before/After side-by-side PDF; every pair must carry the same slide title
  record    review record JSON -> DOCX table (9 columns); fails if any page has no record
  selftest  run the checks on built-in synthetic data

Requirements: poppler-utils (pdftoppm, pdftotext), tesseract (codecheck only),
              Python: pillow, pypdf, python-docx
Exit code is 1 when a check fails or when its input is missing (a missing input is never a PASS).
"""
import argparse, json, os, re, subprocess, sys, tempfile, zipfile, difflib
from PIL import Image, ImageDraw, ImageFont, ImageChops

FONT_CANDIDATES = ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                   '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']


def font(size):
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return ImageFont.truetype(f, size, index=1) if f.endswith('.ttc') else ImageFont.truetype(f, size)
    return ImageFont.load_default()


def need(path):
    if not os.path.exists(path):
        sys.exit(f'FAIL  input not found: {path}')


def pdf_pages(pdf):
    out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True, check=True).stdout
    return int(re.search(r'Pages:\s+(\d+)', out)[1])


def render_page(pdf, page, dpi, out_png, gray=False):
    cmd = ['pdftoppm', '-r', str(dpi), '-png', '-f', str(page), '-l', str(page), '-singlefile']
    if gray:
        cmd.append('-gray')
    subprocess.run(cmd + [pdf, out_png[:-4]], check=True)
    return Image.open(out_png)


# ---------------------------------------------------------------- render
def cmd_render(a):
    need(a.pdf)
    os.makedirs(a.out, exist_ok=True)
    n = pdf_pages(a.pdf)
    subprocess.run(['pdftoppm', '-r', str(a.dpi), '-jpeg', a.pdf, f'{a.out}/p'], check=True)
    files = sorted(f for f in os.listdir(a.out) if re.fullmatch(r'p-\d+\.jpg', f))
    if len(files) != n:
        sys.exit(f'FAIL  {len(files)} images for {n} pages')
    f = font(28)
    for s in range(0, n, 4):
        ims = [Image.open(f'{a.out}/{x}') for x in files[s:s + 4]]
        w, h = ims[0].size
        sheet = Image.new('RGB', (2 * w + 30, 2 * (h + 40) + 10), 'white')
        d = ImageDraw.Draw(sheet)
        for k, im in enumerate(ims):
            x, y = 10 + (k % 2) * (w + 10), 5 + (k // 2) * (h + 40)
            d.text((x, y), f'{a.tag} p.{s + k + 1}', font=f, fill='#1F3A5F')
            sheet.paste(im, (x, y + 35))
            d.rectangle([x, y + 35, x + w, y + 35 + h], outline='#999')
        sheet.save(f'{a.out}/sheet_{s // 4 + 1:02d}.jpg', quality=90)
    print(f'PASS  {n} pages -> {len(files)} images, {(n + 3) // 4} sheets in {a.out}')


# ---------------------------------------------------------------- zoom
def cmd_zoom(a):
    need(a.pdf)
    with tempfile.TemporaryDirectory() as t:
        im = render_page(a.pdf, a.page, a.dpi, f'{t}/z.png')
        w, h = im.size
        y0, y1 = a.y
        x0, x1 = a.x
        im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))).save(a.out)
    print(f'PASS  page {a.page} region x{a.x} y{a.y} -> {a.out}')


# ---------------------------------------------------------------- PPTX text
def pptx_text(pptx):
    """[(slide body text, notes text)] in presentation order."""
    z = zipfile.ZipFile(pptx)
    pres = z.read('ppt/presentation.xml').decode()
    rels = z.read('ppt/_rels/presentation.xml.rels').decode()
    rid = {re.search(r'Id="(\w+)"', t)[1]: re.search(r'Target="([^"]+)"', t)[1]
           for t in re.findall(r'<Relationship [^>]*>', rels)}
    out = []
    for r in re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres):
        s = rid[r]
        x = z.read('ppt/' + s).decode()
        sr = z.read('ppt/slides/_rels/' + s.split('/')[-1] + '.rels').decode()
        m = re.search(r'notesSlides/(notesSlide\d+\.xml)', sr)
        nt = z.read('ppt/notesSlides/' + m[1]).decode() if m else ''
        txt = lambda xml: ' '.join(re.findall(r'<a:t>([^<]*)</a:t>', xml))
        out.append((txt(x), txt(nt)))
    return out


def slide_title(body):
    parts = [p for p in body.split('  ') if p.strip()]
    return parts[0].strip() if parts else ''


# ---------------------------------------------------------------- refcheck
def cmd_refcheck(a):
    books = {}
    for p in a.pptx:
        need(p)
        m = re.search(r'W(\d{2})', os.path.basename(p))
        if not m:
            sys.exit(f'FAIL  no week id in file name: {p}')
        books[int(m[1])] = pptx_text(p)
    count = {w: len(v) for w, v in books.items()}
    bad = []
    for w, slides in books.items():
        for i, (body, notes) in enumerate(slides, 1):
            for src, t in (('body', body), ('notes', notes)):
                for m in re.finditer(r'\bW(\d{2})-(\d+)', t):
                    ww, pp = int(m[1]), int(m[2])
                    if ww in count and not 1 <= pp <= count[ww]:
                        bad.append(f'W{w:02d}-{i} {src}: {m[0]} out of range (W{ww:02d} has {count[ww]} pages)')
            if a.footer and i > 1 and f'W{w:02d}-{i}' not in body:
                bad.append(f'W{w:02d}-{i} body: own page id missing')
    for b in bad:
        print('FAIL ', b)
    print(f'{"PASS" if not bad else "FAIL"}  refcheck: {sum(count.values())} pages, {len(bad)} problems')
    return 1 if bad else 0


# ---------------------------------------------------------------- codecheck
def norm(x):
    return re.sub(r"[^A-Za-z0-9_\[\]:=<>?(){}'.,;+-]", '', x).lower()


def cmd_codecheck(a):
    """Page shows 'lines A-B' of a source file as an image; OCR it and compare each numbered line.
    Low similarity is a pointer to look at that line by eye, not a verdict (OCR misreads code)."""
    need(a.pdf); need(a.src)
    src = open(a.src, encoding='utf-8').read().split('\n')
    with tempfile.TemporaryDirectory() as t:
        render_page(a.pdf, a.page, 300, f'{t}/o.png', gray=True)
        txt = subprocess.run(['tesseract', f'{t}/o.png', '-', '--psm', '6'],
                             capture_output=True, text=True, check=True).stdout
    got = {}
    for L in txt.split('\n'):
        m = re.match(r'\s*(\d{1,3})\s+(.*)$', L)
        if m and a.first <= int(m[1]) <= a.last:
            got[int(m[1])] = m[2]
    rows, low = [], []
    for ln in range(a.first, a.last + 1):
        if ln > len(src) or not src[ln - 1].strip():
            continue
        ref = norm(src[ln - 1])
        g = norm(got.get(ln, ''))
        r = difflib.SequenceMatcher(None, ref, g).ratio() if g else 0.0
        rows.append((ln, r))
        if r < a.threshold:
            low.append((ln, round(r, 2), src[ln - 1].strip()[:70]))
    print(f'code page {a.page}: {len(rows)} source lines, OCR found {len(got)}, below {a.threshold}: {len(low)}')
    for ln, r, s in low:
        print(f'  LOOK  line {ln:>3}  ratio {r:.2f}  {s}')
    if not got:
        print('FAIL  no numbered line recognised on the page')
        return 1
    print('INFO  compare the LOOK lines by eye at zoom; OCR result is not a PASS/FAIL verdict')
    return 0


# ---------------------------------------------------------------- pixdiff
def cmd_pixdiff(a):
    need(a.before); need(a.after)
    nb, na = pdf_pages(a.before), pdf_pages(a.after)
    if nb != na:
        print(f'FAIL  page count {nb} -> {na}')
        return 1
    changed = []
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm', '-r', str(a.dpi), '-png', '-gray', a.before, f'{t}/b'], check=True)
        subprocess.run(['pdftoppm', '-r', str(a.dpi), '-png', '-gray', a.after, f'{t}/a'], check=True)
        fb = sorted(f for f in os.listdir(t) if f.startswith('b-'))
        for f in fb:
            p = int(re.search(r'(\d+)', f)[1])
            bb = ImageChops.difference(Image.open(f'{t}/{f}'), Image.open(f'{t}/a{f[1:]}')).getbbox()
            if bb:
                changed.append(p)
    expected = set(a.expect or [])
    extra, missing = sorted(set(changed) - expected), sorted(expected - set(changed))
    print(f'pages {nb}, changed {changed}')
    if extra:
        print(f'FAIL  unexpected changed pages {extra}')
    if missing:
        print(f'FAIL  expected change not found on pages {missing}')
    print('PASS  only the intended pages changed' if not extra and not missing else 'FAIL  pixdiff')
    return 1 if extra or missing else 0


# ---------------------------------------------------------------- compare
def pdf_titles(pdf):
    out = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, check=True).stdout
    return [re.split(r'\s{2,}', next((l.strip() for l in pg.splitlines() if l.strip()), ''))[0]
            for pg in out.split('\f')]


def cmd_compare(a):
    """items JSON: [{"before": pdf, "after": pdf, "page_before": n|null, "page_after": n, "caption": str}]"""
    need(a.items)
    items = json.load(open(a.items, encoding='utf-8'))
    bad, pages = [], []
    F, f = font(30), font(24)
    with tempfile.TemporaryDirectory() as t:
        for k, it in enumerate(items):
            for key in ('before', 'after'):
                need(it[key])
            ob, na = it.get('page_before'), it['page_after']
            if ob:
                t0, t1 = pdf_titles(it['before'])[ob - 1], pdf_titles(it['after'])[na - 1]
                if t0 != t1:
                    bad.append(f'item {k}: title "{t0}" vs "{t1}"')
            A = render_page(it['after'], na, a.dpi, f'{t}/a{k}.png').convert('RGB')
            w, h = A.size
            B = (render_page(it['before'], ob, a.dpi, f'{t}/b{k}.png').convert('RGB').resize((w, h))
                 if ob else Image.new('RGB', (w, h), '#f4f4f4'))
            P = Image.new('RGB', (2 * w + 60, h + 130), 'white')
            d = ImageDraw.Draw(P)
            d.text((20, 15), it['caption'], font=F, fill='#1F2D3D')
            d.text((20, 80), f'Before (p.{ob})' if ob else 'Before (none - new page)', font=f, fill='#666')
            d.text((w + 40, 80), f'After (p.{na})', font=f, fill='#1F4E79')
            P.paste(B, (20, 115)); P.paste(A, (w + 40, 115))
            d.rectangle([20, 115, 20 + w, 115 + h], outline='#999')
            d.rectangle([w + 40, 115, 2 * w + 40, 115 + h], outline='#1F4E79', width=3)
            pages.append(P)
    for b in bad:
        print('FAIL ', b)
    if bad:
        return 1
    pages[0].save(a.out, save_all=True, append_images=pages[1:], resolution=a.dpi)
    print(f'PASS  {len(pages)} Before/After pages -> {a.out}')
    return 0


# ---------------------------------------------------------------- record
COLS = ['Week', 'Page', 'Slide title', 'Figure / RTL consistency', 'Waveform accuracy',
        'Readability', 'Findings', 'Modified', 'Final verdict']


def cmd_record(a):
    """record JSON: {"W08": {"page_count": 44, "pages": {"20": {"figure": "OK"|"N/A", "waveform": "OK"|"N/A",
       "readability": "OK"|"Minor"|"Fixed", "finding": str, "modified": "No"|"Textbook"|"Distributed file"}}}}
    Titles are read from the PPTX given with --pptx (same week id in the file name)."""
    need(a.records)
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.section import WD_ORIENT
    R = json.load(open(a.records, encoding='utf-8'))
    titles = {}
    for p in a.pptx or []:
        need(p)
        titles[re.search(r'W\d{2}', os.path.basename(p))[0]] = [slide_title(b) for b, _ in pptx_text(p)]
    missing, empty = [], []
    for wk, v in R.items():
        for p in range(1, v['page_count'] + 1):
            rec = v['pages'].get(str(p))
            if rec is None:
                missing.append(f'{wk}-{p}')
            elif not rec.get('finding', '').strip():
                empty.append(f'{wk}-{p}')
    if missing or empty:
        print(f'FAIL  no record: {missing[:20]}{" ..." if len(missing) > 20 else ""}')
        print(f'FAIL  empty finding: {empty[:20]}')
        return 1
    d = Document()
    s = d.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.2)
    d.styles['Normal'].font.size = Pt(8)
    d.add_heading(a.title, 0)
    widths = [1.0, 0.8, 4.4, 1.6, 1.6, 1.5, 11.4, 2.3, 2.0]
    for wk, v in R.items():
        d.add_heading(f'{wk} ({v["page_count"]} pages)', 1)
        t = d.add_table(rows=1, cols=len(COLS)); t.style = 'Table Grid'
        for i, c in enumerate(COLS):
            t.rows[0].cells[i].text = c
        for p in range(1, v['page_count'] + 1):
            r = v['pages'][str(p)]
            title = titles.get(wk, [''] * v['page_count'])[p - 1] if wk in titles else ''
            row = [wk, str(p), title, r.get('figure', 'N/A'), r.get('waveform', 'N/A'),
                   r.get('readability', 'OK'), r['finding'], r.get('modified', 'No'),
                   'PASS' if r.get('modified', 'No') == 'No' else 'PASS (after fix)']
            cs = t.add_row().cells
            for i, x in enumerate(row):
                cs[i].text = x
        for i, col in enumerate(t.columns):
            for c in col.cells:
                c.width = Cm(widths[i])
    d.save(a.out)
    n = sum(v['page_count'] for v in R.values())
    print(f'PASS  {n} pages recorded -> {a.out}')
    return 0


# ---------------------------------------------------------------- selftest
def make_pdf(path, texts):
    pages = []
    for s in texts:
        im = Image.new('RGB', (800, 450), 'white')
        ImageDraw.Draw(im).text((40, 40), s, font=font(36), fill='black')
        pages.append(im)
    pages[0].save(path, save_all=True, append_images=pages[1:], resolution=72)


def cmd_selftest(a):
    fails = 0
    with tempfile.TemporaryDirectory() as t:
        make_pdf(f'{t}/b.pdf', ['Title A', 'Title B', 'Title C'])
        make_pdf(f'{t}/a.pdf', ['Title A', 'Title B changed', 'Title C'])
        ns = argparse.Namespace(before=f'{t}/b.pdf', after=f'{t}/a.pdf', dpi=40, expect=[2])
        fails += cmd_pixdiff(ns) != 0                         # intended change: must PASS
        ns.expect = []
        fails += cmd_pixdiff(ns) != 1                         # unexpected change: must FAIL
        R = {'W01': {'page_count': 2, 'pages': {'1': {'finding': 'checked'}}}}
        json.dump(R, open(f'{t}/r.json', 'w'))
        ns = argparse.Namespace(records=f'{t}/r.json', pptx=None, out=f'{t}/r.docx', title='t')
        fails += cmd_record(ns) != 1                          # page 2 missing: must FAIL
        R['W01']['pages']['2'] = {'finding': 'checked', 'figure': 'OK'}
        json.dump(R, open(f'{t}/r.json', 'w'))
        fails += cmd_record(ns) != 0                          # complete: must PASS
        ns = argparse.Namespace(pdf=f'{t}/b.pdf', out=f'{t}/r', dpi=30, tag='T')
        cmd_render(ns)
        fails += not os.path.exists(f'{t}/r/sheet_01.jpg')
    print('SELFTEST', 'PASS' if not fails else f'FAIL ({fails})')
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('render'); p.add_argument('pdf'); p.add_argument('out'); p.add_argument('--dpi', type=int, default=100); p.add_argument('--tag', default='')
    p = sp.add_parser('zoom'); p.add_argument('pdf'); p.add_argument('page', type=int); p.add_argument('out')
    p.add_argument('--dpi', type=int, default=200); p.add_argument('--x', type=float, nargs=2, default=[0, 1]); p.add_argument('--y', type=float, nargs=2, default=[0, 1])
    p = sp.add_parser('refcheck'); p.add_argument('pptx', nargs='+'); p.add_argument('--no-footer', dest='footer', action='store_false')
    p = sp.add_parser('codecheck'); p.add_argument('pdf'); p.add_argument('page', type=int); p.add_argument('src')
    p.add_argument('first', type=int); p.add_argument('last', type=int); p.add_argument('--threshold', type=float, default=0.75)
    p = sp.add_parser('pixdiff'); p.add_argument('before'); p.add_argument('after'); p.add_argument('--dpi', type=int, default=60); p.add_argument('--expect', type=int, nargs='*')
    p = sp.add_parser('compare'); p.add_argument('items'); p.add_argument('out'); p.add_argument('--dpi', type=int, default=90)
    p = sp.add_parser('record'); p.add_argument('records'); p.add_argument('out'); p.add_argument('--pptx', nargs='*'); p.add_argument('--title', default='Visual Review Record')
    sp.add_parser('selftest')
    a = ap.parse_args()
    rc = globals()['cmd_' + a.cmd](a)
    sys.exit(rc or 0)


if __name__ == '__main__':
    main()
