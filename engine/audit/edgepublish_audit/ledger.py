"""
Drawing ledger.

Every draw call records its geometry here as it draws. The auditors then work
on the ledger instead of re-reading a rendered image, so a defect is reported
in the builder's own coordinates and names.

Coordinate system is the builder's own. The cover builders use a top-left
origin with y growing downward, and flip to PDF space only at draw time.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""

# Cap-height / em ratios, used to turn a baseline into a text bounding box.
CAP_HEIGHT = {
    "Inter": 0.7275,
    "InterDisplay": 0.7275,
    "LiberationSans": 0.729,     # Arial metrics
    "DejaVuSans": 0.7294,
}
CAP_DEFAULT = 0.7275

# Descent below baseline, as a fraction of em.
DESCENT = 0.22


class Ledger:
    """Accumulates boxes, paths, arrowheads and junction dots."""

    def __init__(self, cap=CAP_DEFAULT, descent=DESCENT):
        self.cap = cap
        self.descent = descent
        self.boxes = []      # (label, x0, y0, x1, y1, kind, region)
        self.paths = []      # (label, [(x, y), ...], owner_tuple)
        self.heads = []      # (label, x, y)
        self.dots = []       # (label, x, y)
        self.colors = []     # (label, (r, g, b))

    def reset(self):
        for seq in (self.boxes, self.paths, self.heads, self.dots, self.colors):
            seq.clear()
        return self

    # ---------------- recording ----------------
    def box(self, label, x0, y0, x1, y1, kind="text", region="front"):
        """kind: text | badge | node | rule. node boxes may be touched by their
        own wires; text and badge boxes are checked against each other."""
        self.boxes.append((label,
                           min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1),
                           kind, region))
        return self

    def text_box(self, label, x, baseline_y, width, size,
                 align="left", region="front"):
        """Record a single text line from its baseline and advance width.

        width must already include letter-spacing: for N glyphs with char
        spacing cs, that is stringWidth(s, font, size) + cs * (N - 1).
        Dropping the cs term under-reports a tracked title and lets a
        safe-zone check pass when it should not.

        size and width must be in the same unit as the rest of the ledger. A
        cover builder working in inches passes size in inches (36pt = 0.5in);
        feeding points into an inch ledger inflates every text box by 72x.
        """
        if align == "center":
            x -= width / 2.0
        elif align == "right":
            x -= width
        return self.box(label, x, baseline_y - size * self.cap,
                        x + width, baseline_y + size * self.descent,
                        "text", region)

    def path(self, label, pts, owner=()):
        """Record a polyline. owner lists the boxes this path is allowed to
        touch - normally the node it leaves and the node it enters, plus its
        own label. Keep it minimal: a loose owner list disables the check."""
        pts = [(float(x), float(y)) for x, y in pts]
        if len(pts) < 2:
            raise ValueError(f"path {label!r} needs at least two points")
        self.paths.append((label, pts, tuple(owner)))
        return self

    def head(self, label, x, y):
        """Record an arrowhead tip. It must coincide with an end of a path."""
        self.heads.append((label, float(x), float(y)))
        return self

    def dot(self, label, x, y):
        """Record a junction dot. Only drawn where two or more distinct paths
        meet; a bend in a single path gets no dot."""
        self.dots.append((label, float(x), float(y)))
        return self

    def color(self, label, rgb):
        self.colors.append((label, tuple(int(v) for v in rgb)))
        return self

    # ---------------- helpers ----------------
    @property
    def used_colors(self):
        return sorted({rgb for _, rgb in self.colors})

    def __len__(self):
        return len(self.boxes) + len(self.paths)

    def summary(self):
        return (f"{len(self.boxes)} boxes, {len(self.paths)} paths, "
                f"{len(self.heads)} heads, {len(self.dots)} dots")


def cubic(p0, p1, p2, p3, n=24):
    """Sample a cubic Bezier as a polyline, so curved wires (feedback arcs,
    self-loops) enter the same geometry checks as straight ones."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        x = (u ** 3 * p0[0] + 3 * u * u * t * p1[0]
             + 3 * u * t * t * p2[0] + t ** 3 * p3[0])
        y = (u ** 3 * p0[1] + 3 * u * u * t * p1[1]
             + 3 * u * t * t * p2[1] + t ** 3 * p3[1])
        out.append((x, y))
    return out


def arc(cx, cy, r, a0_deg, a1_deg, n=24):
    """Sample a circular arc as a polyline. Angles in degrees, screen-style
    (y downward), measured counter-clockwise from the +x axis."""
    import math
    out = []
    for i in range(n + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / n)
        out.append((cx + r * math.cos(a), cy - r * math.sin(a)))
    return out
