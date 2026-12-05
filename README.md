# EdgePublish

Personal publishing and review studio for three tracks:
L (lecture PPT), K (Amazon KDP book) and P (journal paper).

## Run

```
pip install -r requirements.txt
streamlit run app.py
```

System packages: poppler-utils, Liberation and DejaVu fonts (see `packages.txt`).

## Layout

| Path | Content |
| --- | --- |
| `app.py` | Streamlit front end |
| `spec/` | Master Specification |
| `engine/text_check.py` | text rules (US English, internal terms, numbering, captions, lecture rules) |
| `engine/pptx_figure_check.py` | figure geometry rules for PPTX |
| `engine/audit/` | print, cover, PDF and image audits (edgepublish_audit) |
| `engine/rules/` | rule files |
| `tools/figure_review_toolkit.py` | page render, zoom, page diff, review record |
| `reference/` | reference figure style |

## Self-tests

```
python engine/text_check.py selftest
python engine/pptx_figure_check.py selftest
python engine/audit/tests/run_tests.py
python tools/figure_review_toolkit.py selftest
```

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
