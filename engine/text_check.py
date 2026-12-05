#!/usr/bin/env python3
"""text_check.py - EdgePublish text rules for DOCX, PPTX and PDF.

Applies the language and numbering rules of the EdgePublish Master Specification
to the readable text of a manuscript. Which rules run depends on the track:

  K  Amazon KDP book (US English)       US, INT, OBS, CLM, numbering, Hangul
  P  journal paper (US English)          same as K
  L  Korean lecture PPT                  LEC rules, INT, numbering of captions

Findings are candidates for a person to judge; the checker never edits a file.

Usage
  python text_check.py check FILE --track K|P|L [--out results.json]
  python text_check.py selftest
Exit code 1 when a finding exists or the input is missing or unreadable.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, 'rules', 'text_rules.json')
HANGUL = re.compile(r'[가-힣]')


def fail(msg):
    print('FAIL  ' + msg)
    sys.exit(1)


# ------------------------------------------------------------------ text extraction
def docx_units(path):
    """[(location, style, text, has_hangul_font)] for paragraphs and table cells."""
    import docx
    d = docx.Document(path)
    out = []
    for i, p in enumerate(d.paragraphs, 1):
        hf = any(r.font.name and HANGUL.search(r.font.name) or (r.font.name or '') in ('Malgun Gothic', 'Batang', 'Gulim', 'Dotum')
                 for r in p.runs)
        out.append((f'paragraph {i}', p.style.name, p.text, hf))
    for t, tb in enumerate(d.tables, 1):
        for r, row in enumerate(tb.rows, 1):
            for c, cell in enumerate(row.cells, 1):
                out.append((f'table {t} row {r} col {c}', 'table', cell.text, False))
    return out


def pptx_units(path):
    from pptx import Presentation
    prs = Presentation(path)
    out = []
    for n, s in enumerate(prs.slides, 1):
        first = True
        for sh in s.shapes:
            texts = []
            if sh.has_text_frame:
                texts = [p.text for p in sh.text_frame.paragraphs]
            elif getattr(sh, 'has_table', False) and sh.has_table:
                texts = [c.text for row in sh.table.rows for c in row.cells]
            for t in texts:
                if t.strip():
                    out.append((f'page {n}', 'title' if first else 'body', t, False))
                    first = False
        if s.has_notes_slide:
            nt = s.notes_slide.notes_text_frame.text
            out.append((f'page {n} notes', 'notes', nt, False))
        else:
            out.append((f'page {n} notes', 'notes', '', False))
    return out


def pdf_units(path):
    r = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True)
    if r.returncode != 0:
        fail(f'pdftotext could not read {path}')
    return [(f'page {i}', 'page', pg, False) for i, pg in enumerate(r.stdout.split('\f'), 1) if pg.strip()]


def load_units(path):
    if not os.path.exists(path):
        fail(f'input not found: {path}')
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.docx':
            return docx_units(path)
        if ext == '.pptx':
            return pptx_units(path)
        if ext == '.pdf':
            return pdf_units(path)
    except zipfile.BadZipFile:
        fail(f'cannot read {path}')
    fail(f'unsupported file type: {ext}')


# ------------------------------------------------------------------ rules
def check(units, track, R):
    F = []

    def add(rule, loc, text, detail):
        F.append({'rule': rule, 'location': loc, 'text': text.strip()[:160], 'detail': detail})

    english = track in ('K', 'P')
    uk = {k.lower(): v for k, v in R['us_spelling'].items()}
    uk_re = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, uk), key=len, reverse=True)) + r')\b', re.I)
    for loc, style, text, hfont in units:
        if not text.strip():
            if track == 'L' and style == 'notes':
                add('LEC-04', loc, '', 'slide has no speaker notes')
            continue
        if english:
            for m in uk_re.finditer(text):
                add('US-01', loc, text, f'"{m.group(0)}" -> "{uk[m.group(0).lower()]}"')
            for word, rule in (('hangul', 'ENG-01'),):
                if HANGUL.search(text):
                    add(rule, loc, text, 'Hangul characters in English publication text')
            if hfont:
                add('TXT-05', loc, text, 'run with a Korean font in an English template')
            for pat in R['absolute_words']:
                for m in re.finditer(pat, text, re.I):
                    add('CLM-01', loc, text, f'"{m.group(0)}" needs evidence (TEC-01)')
        for pat in R['internal_terms']:
            for m in re.finditer(pat, text):
                add('INT-01', loc, text, f'internal term "{m.group(0)}"')
        for pat in R['verification_status']:
            for m in re.finditer(pat, text):
                add('INT-02', loc, text, f'verification status "{m.group(0)}"')
        for pat in R['observation_phrases']:
            for m in re.finditer(pat, text, re.I):
                add('OBS-01', loc, text, f'internal observation "{m.group(0)}"')
        if track == 'L':
            if style == 'title' and (text.strip().endswith('?') or re.search(R['lecture_question_title'], text)):
                add('LEC-01', loc, text, 'question-form title')
            if style == 'title' and re.search(R['lecture_count_title'], text):
                add('LEC-01', loc, text, 'count-based title')
            for word, fix in R['lecture_words'].items():
                if re.search(word, text):
                    add('LEC-06', loc, text, f'"{word}" -> {fix}')
            if style != 'notes' and re.search(R['lecture_rtl_change'], text):
                add('LEC-07', loc, text, 'reads as if the RTL must change')

    # numbering: section headings and captions
    if track in ('K', 'P'):
        heads = [(loc, t.strip()) for loc, st, t, _ in units
                 if re.match(r'^\d+(\.\d+)*\.?\s+\S', t.strip()) and len(t) < 160 and st not in ('table',)
                 and (st.lower().startswith('heading') or st.startswith('번호') or st == 'page')]
        last = []
        for loc, t in heads:
            nums = [int(x) for x in re.match(r'^(\d+(?:\.\d+)*)', t).group(1).split('.')]
            if re.match(r'^\d+\.\d+\.\s', t):
                add('REF-01', loc, t, 'sub-section number ends with a period (inconsistent with "n.m Title")')
            if last:
                ok = (len(nums) == 1 and nums[0] == last[0] + 1) or \
                     (len(nums) == len(last) and nums[:-1] == last[:-1] and nums[-1] == last[-1] + 1) or \
                     (len(nums) == len(last) + 1 and nums[:-1] == last and nums[-1] == 1) or \
                     (len(nums) < len(last) and nums[:-1] == last[:len(nums) - 1] and nums[-1] == last[len(nums) - 1] + 1)
                if not ok:
                    add('REF-01', loc, t, f'section number does not follow {".".join(map(str, last))}')
            last = nums
    for kind in ('Figure', 'Table'):
        caps = [(loc, t.strip(), int(re.match(r'^' + kind + r'\s+(\d+)', t.strip()).group(1)))
                for loc, st, t, _ in units if re.match(r'^' + kind + r'\s+\d+\.', t.strip())]
        seen = []
        for loc, t, n in caps:
            if seen and n != seen[-1] + 1 and n not in seen:
                add('FIG-08', loc, t, f'{kind} {n} follows {kind} {seen[-1]}')
            if n in seen:
                add('FIG-08', loc, t, f'{kind} {n} caption appears twice')
            seen.append(n)
        if english:
            body = ' '.join(t for _, st, t, _ in units)
            for loc, t, n in caps:
                cites = re.findall(r'\b' + kind + r'\s+' + str(n) + r'\b(?!\.)', body)
                if not cites:
                    add('FIG-08', loc, t, f'{kind} {n} is never cited in the text')
    return F


# ------------------------------------------------------------------ commands
def cmd_check(a):
    if not os.path.exists(a.rules):
        fail(f'rule file not found: {a.rules}')
    R = json.load(open(a.rules, encoding='utf-8'))
    units = load_units(a.file)
    if not units:
        fail(f'no text found in {a.file}')
    F = check(units, a.track, R)
    if a.out:
        json.dump({'input': os.path.abspath(a.file), 'track': a.track, 'findings': F},
                  open(a.out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    from collections import Counter
    for r, c in sorted(Counter(f['rule'] for f in F).items()):
        print(f'  {r}: {c}')
    print(f'{"PASS" if not F else "FAIL"}  {len(F)} findings in {len(units)} text units')
    return 1 if F else 0


def cmd_selftest(a):
    R = json.load(open(a.rules, encoding='utf-8'))
    clean = [('p1', 'Heading 1', '1. INTRODUCTION', False),
             ('p2', 'Normal', 'The pipeline register holds the value. Figure 1 shows the datapath.', False),
             ('p3', 'Heading 2', '1.1 Scope', False),
             ('p4', 'Normal', 'Figure 1. Datapath', False),
             ('p5', 'Heading 1', '2. DESIGN', False)]
    bad = 0

    def expect(name, units, track, rule):
        nonlocal bad
        F = check(units, track, R)
        rules = {f['rule'] for f in F}
        ok = (rule is None and not F) or (rule in rules)
        print(f'{"PASS" if ok else "FAIL"}  {name}' + ('' if ok else f'  got {sorted(rules) or "nothing"}'))
        bad += not ok

    expect('clean English text gives no finding', clean, 'K', None)
    expect('British spelling', clean + [('x', 'Normal', 'The colour of the wire.', False)], 'K', 'US-01')
    expect('internal term', clean + [('x', 'Normal', 'See audit2.py and rev24 for details.', False)], 'K', 'INT-01')
    expect('verification status', clean + [('x', 'Normal', 'Board result: NOT VERIFIED', False)], 'K', 'INT-02')
    expect('internal observation', clean + [('x', 'Normal', 'In our run the stall lasted two cycles.', False)], 'K', 'OBS-01')
    expect('absolute claim', clean + [('x', 'Normal', 'The design is guaranteed to work.', False)], 'K', 'CLM-01')
    expect('section gap', clean + [('x', 'Heading 2', '2.2 Gap', False)], 'K', 'REF-01')
    expect('caption never cited', clean + [('x', 'Normal', 'Figure 2. Orphan', False)], 'K', 'FIG-08')
    expect('Hangul in English book', clean + [('x', 'Normal', '한글 문장', False)], 'P', 'ENG-01')
    expect('lecture question title', [('page 1', 'title', '왜 파이프라인인가?', False), ('page 1 notes', 'notes', '노트', False)], 'L', 'LEC-01')
    expect('lecture page word', [('page 1', 'title', 'Datapath 구조', False), ('page 1', 'body', '12쪽 참고', False),
                                  ('page 1 notes', 'notes', '노트', False)], 'L', 'LEC-06')
    expect('lecture missing notes', [('page 1', 'title', 'Datapath 구조', False), ('page 1 notes', 'notes', '', False)], 'L', 'LEC-04')
    r = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'check', '/nonexistent.docx', '--track', 'K'],
                       capture_output=True).returncode
    print(f'{"PASS" if r == 1 else "FAIL"}  missing input returns exit code 1')
    bad += r != 1
    print('SELFTEST', 'PASS' if not bad else f'FAIL ({bad})')
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('check')
    p.add_argument('file')
    p.add_argument('--track', choices=['K', 'P', 'L'], required=True)
    p.add_argument('--out')
    p.add_argument('--rules', default=RULES)
    p = sp.add_parser('selftest')
    p.add_argument('--rules', default=RULES)
    a = ap.parse_args()
    sys.exit(globals()['cmd_' + a.cmd](a) or 0)


if __name__ == '__main__':
    main()
