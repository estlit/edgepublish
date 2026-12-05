# EdgePublish Audit Toolkit

Deliverable checks for code-drawn covers, figures and print PDFs.

Every builder records its geometry into a ledger while it draws. The auditors
read the ledger, not a rendered image, so a finding names the element and the
coordinates the builder used.

## Install

Python 3.9 or later.

```
pip install pypdf pillow numpy reportlab
```

`pdffonts` (poppler-utils) is needed for the font check. A FOGRA39 ICC profile
is needed for the colour check; point `EDGEPUBLISH_CMYK_ICC` at it if it is not
in a standard location. Both are reported as failed checks when absent, never
as skipped ones.

## Command line

```
python -m edgepublish_audit.cli --pdf cover.pdf --trim 17.612x8.750
python -m edgepublish_audit.cli --pdf ebook.pdf --rgb --min-stroke 0.1
python -m edgepublish_audit.cli --image cover.png --size 1200x781 \
    --max-mb 2.5 --minimal-chunks
```

Exit status is 0 only when every check passed.

## Library

```python
from edgepublish_audit import CoverGeometry, Ledger, figure_audit, \
    pdf_ops_audit, print_layout_audit
from edgepublish_audit.report import merge

geom = CoverGeometry(8.5, 8.5, 160, "white")
ledger = Ledger()
# ... the builder records into ledger as it draws ...

reports = [
    print_layout_audit.audit(ledger, geom),
    figure_audit.audit(ledger, canvas=(geom.width, geom.height),
                       clear_pad=0.04, label_pad=0.02, head_tol=0.02),
    pdf_ops_audit.audit("cover.pdf", min_stroke=0.25,
                        trim=(geom.width, geom.height)),
]
ok = all(r.show() for r in reports) and merge("cover", reports).show()
```

`examples/instrumented_builder.py` is a runnable cover builder wired to all
three auditors.

## Modules

| Module | Checks |
| --- | --- |
| `ledger` | drawing ledger; `cubic` and `arc` sample curves into polylines |
| `geometry` | segment / box primitives |
| `figure_audit` | wires crossing boxes, floating arrowheads, label overlap, junction dots, canvas overflow |
| `print_layout_audit` | spine width, safe zones, barcode exclusion, total area coverage |
| `pdf_ops_audit` | DeviceRGB operators, stroke widths, font embedding, page box |
| `image_spec_audit` | pixel size, mode, file size, filename, PNG chunks, content credentials |
| `colorman` | sRGB to FOGRA39 CMYK under a TAC limit |
| `report` | common result structure; an empty report is a failure |

## Tests

```
python tests/run_tests.py
```

Five modules, built from defects that reached a deliverable: an inverted
clipping predicate, a spine width measured from the wrong guide lines, a wire
routed through a register box, a floating arrowhead, a font table parsed by
whitespace, and a content-credentials chunk that caused an upload rejection.

## Scope

The geometry audit cannot judge optical balance, whether an icon reads as its
subject, or whether a type size suits a layout. Those still need a 2x render
looked at by eye.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
