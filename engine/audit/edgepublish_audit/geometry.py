"""
Segment / box primitives shared by the auditors.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""


def seg_hits_box(p, q, rect, pad=0.0):
    """Does segment p-q meet the axis-aligned rect, inflated by pad?

    rect is (x0, y0, x1, y1), already normalised. A degenerate segment
    (p == q) reduces to a point-in-rect test, which the junction-dot check
    relies on.

    Liang-Barsky parametric clip. The sign convention matters: for each edge
    the pair is (p_, q_) with p_ the outward-normal component of the direction
    and q_ the signed distance of the start point from that edge. p_ < 0 moves
    the entry parameter, p_ > 0 the exit parameter. Getting this backwards
    yields a checker that reports PASS on crossing wires, so keep
    tests/test_geometry.py passing after any edit here.
    """
    x0, y0, x1, y1 = rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad
    (ax, ay), (bx, by) = p, q
    dx, dy = bx - ax, by - ay
    t_enter, t_exit = 0.0, 1.0
    for p_, q_ in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if p_ == 0:
            if q_ < 0:                      # parallel to this edge, outside it
                return False
            continue
        r = q_ / p_
        if p_ < 0:
            t_enter = max(t_enter, r)
        else:
            t_exit = min(t_exit, r)
        if t_enter > t_exit:
            return False
    return True


def boxes_overlap(a, b, pad=0.0):
    """a and b are ledger box tuples (label, x0, y0, x1, y1, ...)."""
    return not (a[3] + pad <= b[1] or a[1] >= b[3] + pad
                or a[4] + pad <= b[2] or a[2] >= b[4] + pad)


def rect_of(box):
    """(x0, y0, x1, y1) of a ledger box tuple."""
    return (box[1], box[2], box[3], box[4])


def seg_rect(p, q):
    """Bounding rect of a segment."""
    return (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))


def clearance(box, rect):
    """Shortest distance from a ledger box to a rect; 0.0 if they overlap."""
    bx0, by0, bx1, by1 = rect_of(box)
    rx0, ry0, rx1, ry1 = rect
    dx = max(rx0 - bx1, bx0 - rx1, 0.0)
    dy = max(ry0 - by1, by0 - ry1, 0.0)
    return (dx * dx + dy * dy) ** 0.5
