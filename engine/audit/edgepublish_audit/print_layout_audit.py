"""
KDP cover layout audit: safe zones, barcode exclusion, colour load.

Geometry is in inches, measured from the canvas TOP-LEFT corner, matching the
cover builders. Spine width comes from the page count and the paper caliper;
measure the KDP template's guide-line CENTRES, not their outer edges - reading
the outer edges put the spine 0.015 in too wide on the first build.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from . import colorman
from .report import Report

# Paper caliper, inches per page.
CALIPER = {
    "white": 0.002252,
    "cream": 0.0025,
    "premium_color": 0.002347,
    "standard_color": 0.002252,
}

BLEED = 0.125
BARCODE_W, BARCODE_H = 2.0, 1.2       # KDP barcode exclusion zone
SAFE_MARGIN = 0.125                   # from trim, for front and back
SPINE_SAFE = 0.0625                   # from each spine fold


def spine_width(pages, paper="white"):
    if paper not in CALIPER:
        raise ValueError(f"unknown paper {paper!r}; one of {sorted(CALIPER)}")
    if pages < 24 or pages % 2:
        raise ValueError(f"page count {pages} is not a valid KDP interior")
    return round(pages * CALIPER[paper], 4)


class CoverGeometry:
    """Full-wrap cover geometry for one trim size and page count."""

    def __init__(self, trim_w, trim_h, pages, paper="white"):
        self.trim_w, self.trim_h = float(trim_w), float(trim_h)
        self.pages, self.paper = pages, paper
        self.spine = spine_width(pages, paper)
        self.width = 2 * trim_w + self.spine + 2 * BLEED
        self.height = trim_h + 2 * BLEED

        b0 = BLEED
        self.back_trim = (b0, b0 + trim_w)
        self.spine_x = (self.back_trim[1], self.back_trim[1] + self.spine)
        self.front_trim = (self.spine_x[1], self.spine_x[1] + trim_w)

        self.safe_back = (self.back_trim[0] + SAFE_MARGIN,
                          self.back_trim[1] - SAFE_MARGIN)
        self.safe_front = (self.front_trim[0] + SAFE_MARGIN,
                           self.front_trim[1] - SAFE_MARGIN)
        self.safe_spine = (self.spine_x[0] + SPINE_SAFE,
                           self.spine_x[1] - SPINE_SAFE)
        self.safe_y = (BLEED + SAFE_MARGIN, BLEED + trim_h - SAFE_MARGIN)

        # Barcode sits at the lower right of the back cover.
        bx1 = self.back_trim[1] - 0.25
        by1 = BLEED + trim_h - 0.25
        self.barcode = (bx1 - BARCODE_W, by1 - BARCODE_H, bx1, by1)

    @property
    def zones(self):
        return {"back": self.safe_back,
                "spine": self.safe_spine,
                "front": self.safe_front}

    def describe(self):
        return (f"{self.trim_w}x{self.trim_h}in, {self.pages}p {self.paper}, "
                f"spine {self.spine:.4f}in, canvas "
                f"{self.width:.3f}x{self.height:.3f}in")


def audit(ledger, geom, tac_max=colorman.TAC_MAX, require_cmyk=True,
          verbose=False):
    """Check every recorded box against its region's safe zone and the barcode
    exclusion zone, then check the colour load of every recorded colour."""
    rep = Report("print layout")
    if not ledger.boxes:
        rep.failed("layout", "ledger holds no boxes; nothing was checked")
        return rep

    zones = geom.zones
    bx0, by0, bx1, by1 = geom.barcode
    worst = None
    bad = 0
    for label, x0, y0, x1, y1, kind, region in ledger.boxes:
        if region not in zones:
            rep.failed(f"region: {label}",
                       f"unknown region {region!r}; not checked against a zone")
            bad += 1
            continue
        zx0, zx1 = zones[region]
        margin = min(x0 - zx0, zx1 - x1,
                     y0 - geom.safe_y[0], geom.safe_y[1] - y1)
        hits_barcode = not (x1 <= bx0 or x0 >= bx1 or y1 <= by0 or y0 >= by1)
        gap = 0.0 if hits_barcode else (
            (max(bx0 - x1, x0 - bx1, 0.0) ** 2
             + max(by0 - y1, y0 - by1, 0.0) ** 2) ** 0.5)
        detail = (f"{region} x[{x0:.3f},{x1:.3f}] y[{y0:.3f},{y1:.3f}] "
                  f"safe_margin={margin:.3f} barcode_clear={gap:.3f}")
        if margin < 0:
            rep.failed(f"safe zone: {label}", detail)
            bad += 1
        elif hits_barcode:
            rep.failed(f"barcode: {label}", detail)
            bad += 1
        elif verbose:
            rep.passed(label, detail)
        if worst is None or margin < worst[1]:
            worst = (label, margin)

    if not bad:
        rep.passed("safe zones and barcode",
                   f"{len(ledger.boxes)} element(s), tightest margin "
                   f"{worst[1]:.3f}in at {worst[0]}")

    used = ledger.used_colors
    if not used:
        if require_cmyk:
            rep.failed("colour load", "no colour recorded; TAC unchecked")
        else:
            rep.passed("colour load", "colour check not requested")
    elif not colorman.available():
        rep.failed("colour load",
                   "no FOGRA39 ICC profile found; set EDGEPUBLISH_CMYK_ICC")
    else:
        rows = [(colorman.to_cmyk(c)[2], c, colorman.to_cmyk(c)[3])
                for c in used]
        rows.sort(reverse=True)
        tac, worst_c, _ = rows[0]
        max_de = max(r[2] for r in rows)
        rep.add(f"TAC <= {tac_max:g}%", tac <= tac_max,
                f"{len(used)} colour(s), max TAC {tac}% at rgb{worst_c}, "
                f"max dE {max_de:.2f}")
    return rep
