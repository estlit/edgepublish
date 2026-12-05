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
| `engine/change_report.py` | page-by-page and overall changes between two versions, as a Word report |
| `engine/audit/` | print, cover, PDF and image audits (edgepublish_audit) |
| `engine/rules/` | rule files |
| `tools/figure_review_toolkit.py` | page render, zoom, page diff, review record |
| `reference/` | reference figure style |

## Change report

```
python engine/change_report.py diff OLD.pptx NEW.pptx --out NEW_changes.docx
python engine/change_report.py diff OLD.docx NEW.docx --old-pdf OLD.pdf --new-pdf NEW.pdf --out NEW_changes.docx
```

Optional `--reasons reasons.json` (`{"overall": "...", "pages": {"12": "..."}}`) adds the reason for each change.

## Self-tests

```
python engine/text_check.py selftest
python engine/pptx_figure_check.py selftest
python engine/change_report.py selftest
python engine/audit/tests/run_tests.py
python tools/figure_review_toolkit.py selftest
```

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
