"""
End-to-end example: a KDP cover builder instrumented with the ledger.

The pattern that makes the audit possible: every draw call records its own
geometry as it draws. Nothing is measured off a rendered image afterwards, so
a finding names the element and the coordinates the builder used.

Run:
  python examples/instrumented_builder.py out.pdf

Needs reportlab and one TrueType family. Falls back through a few common font
locations and stops with a clear message if none is found.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from edgepublish_audit import CoverGeometry, Ledger, colorman
from edgepublish_audit import figure_audit, pdf_ops_audit, print_layout_audit
from edgepublish_audit.report import merge

PT = 1.0 / 72.0

FONT_DIRS = (
    "/usr/share/fonts/truetype/liberation/",
    "/usr/share/fonts/liberation/",
    "/usr/share/fonts/truetype/dejavu/",
    "C:/Windows/Fonts/",
)
FAMILY = (
    ("Sans", ("LiberationSans-Regular.ttf", "DejaVuSans.ttf", "arial.ttf")),
    ("Sans-Bold", ("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf")),
)


def register_fonts():
    for name, candidates in FAMILY:
        for d in FONT_DIRS:
            for c in candidates:
                p = os.path.join(d, c)
                if os.path.isfile(p):
                    pdfmetrics.registerFont(TTFont(name, p))
                    break
            else:
                continue
            break
        else:
            raise SystemExit(
                f"no TrueType font found for {name}; "
                f"looked for {candidates} in {FONT_DIRS}")


# ---------------- the instrumented builder ----------------
class CoverBuilder:
    """Draws in inches from the canvas top-left, and records as it draws."""

    def __init__(self, path, geom, ledger):
        self.geom = geom
        self.L = ledger
        self.c = canvas.Canvas(path,
                               pagesize=(geom.width * 72, geom.height * 72),
                               # reportlab's default initial font is an
                               # unembedded Helvetica; name a real one here
                               initialFontName="Sans", initialFontSize=10)
        self.c.setTitle("EdgePublish audit example")

    def _y(self, y_in):
        return (self.geom.height - y_in) * 72.0

    def fill_cmyk(self, rgb):
        """Set the fill colour and record it, so TAC is audited later."""
        cmyk, _proof, _tac, _de = (colorman.to_cmyk(rgb)
                                   if colorman.available()
                                   else ((0, 0, 0, 1.0), rgb, 0, 0))
        self.L.color(f"rgb{rgb}", rgb)
        self.c.setFillColor(CMYKColor(*cmyk))

    def text(self, label, x, y, s, font, size_pt, rgb,
             cs=0.0, align="left", region="front"):
        """One line of type. size_pt is in points; the ledger keeps inches."""
        w_pt = pdfmetrics.stringWidth(s, font, size_pt) + cs * (len(s) - 1)
        w_in = w_pt / 72.0
        x_in = x - w_in / 2.0 if align == "center" else (
            x - w_in if align == "right" else x)
        self.fill_cmyk(rgb)
        t = self.c.beginText()
        t.setTextOrigin(x_in * 72, self._y(y))
        t.setFont(font, size_pt)
        t.setCharSpace(cs)
        t.textOut(s)
        self.c.drawText(t)
        self.L.text_box(label, x_in, y, w_in, size_pt * PT,
                        align="left", region=region)
        return w_in

    def rule(self, label, x0, y, x1, rgb, weight_pt=0.75, region="front"):
        """A hairline. weight stays above the press minimum."""
        self.fill_cmyk(rgb)
        self.c.setLineWidth(weight_pt)
        self.c.setStrokeColor(self.c._fillColorObj)
        self.c.line(x0 * 72, self._y(y), x1 * 72, self._y(y))
        h_in = weight_pt * PT / 2.0
        self.L.box(label, x0, y - h_in, x1, y + h_in, "rule", region)
        self.L.path(f"{label}_path", [(x0, y), (x1, y)], owner=(label,))

    def save(self):
        self.c.showPage()
        self.c.save()


IVORY = (241, 229, 200)
GOLD = (201, 166, 90)


def build(path):
    g = CoverGeometry(8.5, 8.5, 160, "white")
    L = Ledger()
    b = CoverBuilder(path, g, L)

    fx0 = g.safe_front[0]
    b.text("title", fx0, 2.10, "SEMICONDUCTOR", "Sans-Bold", 46, IVORY)
    b.text("title2", fx0, 2.80, "CAREER LANDSCAPE", "Sans-Bold", 46, IVORY)
    b.rule("rule", fx0, 3.20, g.safe_front[1], GOLD, 0.75)
    b.text("kicker", fx0, 3.70, "THE SEVEN ENGINEERING WORLDS",
           "Sans", 13, GOLD, cs=1.6)
    b.text("author", g.safe_front[1], 8.30, "ROGER KIM", "Sans-Bold", 16,
           IVORY, align="right")

    bx0 = g.safe_back[0]
    b.text("blurb", bx0, 1.20,
           "A practical guide to 35 engineering careers.", "Sans", 12, IVORY,
           region="back")

    # A 0.36in spine leaves a 0.235in safe band, so horizontal type here has
    # to stay small. On a real cover the spine text is rotated instead.
    b.text("spine", g.spine_x[0] + g.spine / 2, 4.25, "KIM", "Sans-Bold", 7,
           IVORY, align="center", region="spine")

    b.save()
    return g, L


def main(path="example_cover.pdf"):
    register_fonts()
    geom, ledger = build(path)
    print(f"built {path}: {geom.describe()}")
    print(f"ledger: {ledger.summary()}")
    print()

    # Tolerances carry the ledger's unit. This ledger is in inches, so the
    # pixel defaults of figure_audit would demand inches of clearance.
    reports = [
        print_layout_audit.audit(ledger, geom, require_cmyk=False),
        figure_audit.audit(ledger, canvas=(geom.width, geom.height),
                           clear_pad=0.04, label_pad=0.02, head_tol=0.02),
        pdf_ops_audit.audit(path, min_stroke=0.25, want_cmyk=True,
                            trim=(geom.width, geom.height)),
    ]
    ok = True
    for r in reports:
        ok &= r.show()
        print()
    ok &= merge("cover deliverable", reports).show()
    if not colorman.available():
        print("  note: no FOGRA39 ICC profile on this machine, so the TAC "
              "check was not exercised; set EDGEPUBLISH_CMYK_ICC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "example_cover.pdf"))
