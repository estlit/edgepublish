"""
Geometry audit for code-drawn figures: diagrams, covers, schematics.

Reports:
  - unknown owner name (a typo here silently disables the wire check)
  - element outside the canvas
  - element outside a named safe zone
  - label box overlapping another label box
  - a wire crossing a box it does not connect to      <- the arrow check
  - an arrowhead that sits on no path end              <- a floating head
  - a junction dot where fewer than two paths meet

What this cannot judge: optical balance, whether an icon reads as its subject,
whether a title size suits the layout. Those still need a 2x render looked at
by eye.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from .geometry import boxes_overlap, clearance, rect_of, seg_hits_box, seg_rect
from .report import Report

LABEL_KINDS = ("text", "badge")


def audit(ledger, canvas=None, zones=None, clear_pad=3.0, label_pad=2.0,
          head_tol=1.5, accepted=(), min_clearance=None, verbose=False):
    """
    canvas         (w, h); every box corner and path point must lie inside it
    zones          {box_label: (x0, y0, x1, y1)} a box must stay inside its zone
    clear_pad      wire-to-box clearance demanded, IN BUILDER UNITS
    label_pad      label-to-label clearance demanded, IN BUILDER UNITS
    head_tol       how close an arrowhead must sit to a path end

    The three tolerances carry the builder's own unit. The defaults suit a
    pixel canvas (1200x781). An inch-based cover needs inch-sized values, for
    example clear_pad=0.04, label_pad=0.02, head_tol=0.02. Passing pixel
    defaults to an inch ledger demands inches of clearance and makes almost
    everything collide, so a tolerance that is large against the canvas is
    reported as a configuration failure rather than acted on.
    accepted       ((path_label, box_label), ...) crossings reviewed and allowed
    min_clearance  if set, also report every wire-box gap below this value as
                   a warning-level failure, so near misses surface before a
                   later edit turns them into contacts
    """
    rep = Report("figure")
    findings = []

    if not ledger.boxes and not ledger.paths:
        rep.failed("empty ledger",
                   "nothing was recorded; no geometry was checked")
        return rep

    # A tolerance worth more than 2% of the shorter canvas side is almost
    # always a unit mix-up (pixel defaults handed to an inch ledger). Report
    # it instead of emitting a collision for every pair of elements.
    if canvas is not None:
        bound = 0.02 * min(canvas)
        for name, value in (("clear_pad", clear_pad), ("label_pad", label_pad),
                            ("head_tol", head_tol)):
            if value > bound:
                findings.append(
                    ("tolerance", name,
                     f"{value:g} exceeds 2% of the canvas ({bound:.4g}); "
                     "check the unit of the ledger"))

    known = {b[0] for b in ledger.boxes}

    # An owner that names no box is a typo, and a typo here means the wire is
    # excluded from nothing - or from the wrong thing. Fail loudly.
    for label, _, owner in ledger.paths:
        unknown = [o for o in owner if o not in known and o != label]
        if unknown:
            findings.append(("bad owner", label, f"unknown box(es): {unknown}"))
    for pl, bl in accepted:
        if bl not in known:
            findings.append(("bad accepted", f"{pl} x {bl}",
                             "box label not in ledger"))

    if canvas is not None:
        w, h = canvas
        for b in ledger.boxes:
            if b[1] < -1 or b[3] > w + 1 or b[2] < -1 or b[4] > h + 1:
                findings.append(("canvas", b[0],
                                 f"x[{b[1]:.1f},{b[3]:.1f}] "
                                 f"y[{b[2]:.1f},{b[4]:.1f}]"))
        for label, pts, _ in ledger.paths:
            for x, y in pts:
                if not (-1 <= x <= w + 1 and -1 <= y <= h + 1):
                    findings.append(("canvas", label, f"point ({x:.1f},{y:.1f})"))
    else:
        findings.append(("no canvas", "-",
                         "canvas size not given, overflow unchecked"))

    if zones:
        for b in ledger.boxes:
            z = zones.get(b[0])
            if z is None:
                continue
            if not (z[0] <= b[1] and b[3] <= z[2]
                    and z[1] <= b[2] and b[4] <= z[3]):
                findings.append(("zone", b[0], f"outside {z}"))

    labels = [b for b in ledger.boxes if b[5] in LABEL_KINDS]
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            if boxes_overlap(a, b, label_pad):
                findings.append(("label/label", f"{a[0]} x {b[0]}",
                                 "boxes overlap"))

    ok_pairs = set(accepted)
    tight = []
    for label, pts, owner in ledger.paths:
        for b in ledger.boxes:
            if b[0] in owner or b[0] == label or (label, b[0]) in ok_pairs:
                continue
            crossed = None
            gap = None
            for p, q in zip(pts, pts[1:]):
                if seg_hits_box(p, q, rect_of(b), clear_pad):
                    crossed = (p, q)
                    break
                d = clearance(b, seg_rect(p, q))
                gap = d if gap is None else min(gap, d)
            if crossed:
                (p, q) = crossed
                findings.append(("path/box", f"{label} x {b[0]}",
                                 f"segment ({p[0]:.1f},{p[1]:.1f})-"
                                 f"({q[0]:.1f},{q[1]:.1f})"))
            elif min_clearance is not None and gap is not None \
                    and gap < min_clearance:
                tight.append((f"{label} x {b[0]}", gap))

    for who, gap in tight:
        findings.append(("tight gap", who,
                         f"{gap:.1f} < {min_clearance} units"))

    ends = [(x, y) for _, pts, _ in ledger.paths for x, y in (pts[0], pts[-1])]
    for label, x, y in ledger.heads:
        near = any(abs(x - px) <= head_tol and abs(y - py) <= head_tol
                   for px, py in ends)
        if not near:
            findings.append(("floating head", label,
                             f"({x:.1f},{y:.1f}) sits on no path end"))

    for label, x, y in ledger.dots:
        on = {pl for pl, pts, _ in ledger.paths
              for p, q in zip(pts, pts[1:])
              if seg_hits_box((x, y), (x, y), seg_rect(p, q), 1.5)}
        if len(on) < 2:
            findings.append(("junction dot", label,
                             f"({x:.1f},{y:.1f}) on {len(on)} path(s): "
                             f"{sorted(on) or 'none'}"))

    for kind, who, detail in findings:
        rep.failed(f"{kind}: {who}", detail)
    if not findings:
        rep.passed("geometry", ledger.summary() if verbose else "clean")
    return rep
