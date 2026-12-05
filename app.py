"""EdgePublish - personal publishing and review studio (Streamlit front end).

The page only calls the engines in engine/ and shows their results.
Tracks: L = lecture PPT, K = Amazon KDP book, P = journal paper.
"""
import io
import json
import os
import subprocess
import sys
import tempfile

import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(ROOT, 'engine')
VERSION = '0.3.0'
TRACKS = {'L': 'Lecture PPT', 'K': 'Amazon KDP book', 'P': 'Journal paper'}

st.set_page_config(page_title='EdgePublish', layout='wide')
st.sidebar.markdown(f'**EdgePublish** {VERSION}')
st.sidebar.caption('Personal publishing and review studio')


def run(args, cwd=ENGINE):
    r = subprocess.run([sys.executable, '-I'] + args, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def save(upload, folder):
    path = os.path.join(folder, upload.name)
    with open(path, 'wb') as f:
        f.write(upload.getbuffer())
    return path


tab_check, tab_spec, tab_tools = st.tabs(['Review', 'Specification', 'Review packages'])

with tab_check:
    c1, c2 = st.columns([1, 2])
    track = c1.radio('Track', list(TRACKS), format_func=lambda k: f'{k} - {TRACKS[k]}')
    doc = c2.file_uploader('Manuscript (PPTX, DOCX or PDF)', type=['pptx', 'docx', 'pdf'])
    pdf = c2.file_uploader('Rendered PDF of the same manuscript (for figure crops and print checks)', type=['pdf'])
    if st.button('Run review', type='primary', disabled=doc is None):
        with tempfile.TemporaryDirectory() as t:
            src = save(doc, t)
            pdfp = save(pdf, t) if pdf else (src if src.lower().endswith('.pdf') else None)
            results = []
            # text rules
            rc, out = run(['text_check.py', 'check', src, '--track', track, '--out', f'{t}/text.json'])
            text = json.load(open(f'{t}/text.json')) if os.path.exists(f'{t}/text.json') else None
            results.append(('Text rules', rc, out))
            # figure geometry (PPTX only)
            fig = None
            if src.lower().endswith('.pptx'):
                rc, out = run(['pptx_figure_check.py', 'check', src, '--out', f'{t}/fig.json'])
                fig = json.load(open(f'{t}/fig.json')) if os.path.exists(f'{t}/fig.json') else None
                results.append(('Figure geometry', rc, out))
            # print checks (PDF of a KDP book)
            if track == 'K' and pdfp:
                rc, out = run(['-m', 'edgepublish_audit.cli', '--pdf', pdfp, '--rgb'], cwd=os.path.join(ENGINE, 'audit'))
                results.append(('PDF print checks', rc, out))
            st.subheader('Summary')
            cols = st.columns(len(results))
            for col, (name, rc, out) in zip(cols, results):
                col.metric(name, 'PASS' if rc == 0 else 'FINDINGS')
            for name, rc, out in results:
                with st.expander(f'{name} - log'):
                    st.code(out[-4000:])
            if text and text['findings']:
                st.subheader('Text findings')
                st.dataframe(text['findings'], use_container_width=True, hide_index=True)
            if fig and fig['findings']:
                st.subheader('Figure findings')
                rows = [{'page': f['page'], 'rule': f['rule'], 'detail': f['detail'], 'shapes': ', '.join(f['shapes'])}
                        for f in fig['findings']]
                st.dataframe(rows, use_container_width=True, hide_index=True)
                if pdfp:
                    rc, out = run(['pptx_figure_check.py', 'crops', pdfp, f'{t}/fig.json', '--out', f'{t}/crops', '--dpi', '150'])
                    if rc == 0:
                        files = sorted(os.listdir(f'{t}/crops'))[:60]
                        st.caption(f'First {len(files)} of {len(fig["findings"])} findings, outlined in blue')
                        grid = st.columns(3)
                        for i, f in enumerate(files):
                            grid[i % 3].image(f'{t}/crops/{f}', caption=f, use_container_width=True)
                    else:
                        st.warning(out[-500:])
            st.info('Every finding is a candidate. A person decides: fix, intended, or false alarm.')

with tab_spec:
    specs = sorted(f for f in os.listdir(os.path.join(ROOT, 'spec')) if f.endswith('.md'))
    if not specs:
        st.error('No specification file found in spec/.')
    else:
        st.caption(specs[-1])
        st.markdown(open(os.path.join(ROOT, 'spec', specs[-1]), encoding='utf-8').read())

with tab_tools:
    st.markdown('All review packages are kept and run from this repository.')
    st.table([
        {'package': 'engine/text_check.py', 'checks': 'US English, internal terms, verification status, claims, numbering, captions, lecture rules'},
        {'package': 'engine/pptx_figure_check.py', 'checks': 'wires, arrowheads, blocks, labels in PPTX figures'},
        {'package': 'engine/audit (edgepublish_audit)', 'checks': 'ledger figures, cover spine and safe zones, PDF colour, strokes, fonts, image chunks'},
        {'package': 'tools/figure_review_toolkit.py', 'checks': 'page render, zoom, references, code OCR, page diff, review record'},
    ])
    if st.button('Run all self-tests'):
        for name, args, cwd in [('text_check', ['text_check.py', 'selftest'], ENGINE),
                                ('pptx_figure_check', ['pptx_figure_check.py', 'selftest'], ENGINE),
                                ('edgepublish_audit', ['tests/run_tests.py'], os.path.join(ENGINE, 'audit')),
                                ('figure_review_toolkit', ['figure_review_toolkit.py', 'selftest'], os.path.join(ROOT, 'tools'))]:
            rc, out = run(args, cwd)
            (st.success if rc == 0 else st.error)(f'{name}: {"PASS" if rc == 0 else "FAIL"}')
            with st.expander(f'{name} - log'):
                st.code(out[-3000:])
