"""
EdgePublish audit toolkit.

Deliverable checks for code-drawn covers, figures and print PDFs, written so a
defect is reported in the builder's own coordinates and element names rather
than found by looking at a rendered preview.

Modules
  ledger             drawing ledger every builder records into while drawing
  geometry           segment / box primitives
  figure_audit       wires, arrowheads, labels, junction dots
  print_layout_audit KDP safe zones, barcode exclusion, colour load
  pdf_ops_audit      PDF content stream: colour space, strokes, fonts, page box
  image_spec_audit   raster size, mode, filename, PNG chunks
  colorman           sRGB -> FOGRA39 CMYK under a TAC limit
  report             common result structure; an empty report is a failure

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
__version__ = "1.0.0"

from . import (colorman, figure_audit, geometry, image_spec_audit, ledger,
               pdf_ops_audit, print_layout_audit, report)
from .ledger import Ledger, arc, cubic
from .print_layout_audit import CoverGeometry, spine_width
from .report import Report, merge

__all__ = [
    "__version__",
    "Ledger", "cubic", "arc",
    "CoverGeometry", "spine_width",
    "Report", "merge",
    "ledger", "geometry", "figure_audit", "print_layout_audit",
    "pdf_ops_audit", "image_spec_audit", "colorman", "report",
]
