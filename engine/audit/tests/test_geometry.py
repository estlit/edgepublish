"""
Fixed cases for seg_hits_box.

The first version of this predicate had the Liang-Barsky signs inverted. It
still reported PASS on a full figure audit, because an inverted predicate
simply finds nothing. These cases exist so that mistake cannot return.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from edgepublish_audit.geometry import (boxes_overlap, clearance,
                                        seg_hits_box, seg_rect)

BOX = (10.0, 10.0, 20.0, 20.0)

CASES = [
    (((15, 0), (15, 30)), True, "vertical through"),
    (((0, 15), (30, 15)), True, "horizontal through"),
    (((0, 0), (5, 5)), False, "wholly outside"),
    (((15, 15), (15, 15)), True, "degenerate point inside"),
    (((5, 5), (5, 5)), False, "degenerate point outside"),
    (((0, 0), (30, 30)), True, "diagonal through"),
    # x + y = 30 touches (10,20) and (20,10): it clips the box corner to
    # corner, so this is a hit, not a miss.
    (((0, 30), (30, 0)), True, "diagonal along the anti-corner"),
    (((15, 0), (15, 9)), False, "stops short of the box"),
    (((25, 10), (25, 20)), False, "parallel, outside"),
    (((15, 21), (15, 30)), False, "starts past the box"),
    (((10, 10), (10, 10)), True, "point on a corner"),
    (((0, 5), (30, 5)), False, "horizontal above the box"),
]


def run():
    fails = 0
    for (p, q), want, name in CASES:
        got = seg_hits_box(p, q, BOX, 0.0)
        ok = got == want
        fails += not ok
        print(f"  {'OK  ' if ok else 'FAIL'} {name:34s} got={got} want={want}")

    # pad widens the box
    got = seg_hits_box((15, 0), (15, 9), BOX, 2.0)
    ok = got is True
    fails += not ok
    print(f"  {'OK  ' if ok else 'FAIL'} {'pad admits a near miss':34s} "
          f"got={got} want=True")

    # overlap and clearance
    a = ("a", 0.0, 0.0, 10.0, 10.0, "text", "front")
    b = ("b", 11.0, 0.0, 20.0, 10.0, "text", "front")
    checks = [
        (boxes_overlap(a, b, 0.0) is False, "disjoint boxes do not overlap"),
        (boxes_overlap(a, b, 2.0) is True, "pad makes them overlap"),
        (abs(clearance(a, (11.0, 0.0, 20.0, 10.0)) - 1.0) < 1e-9,
         "clearance is 1.0"),
        (clearance(a, (5.0, 5.0, 6.0, 6.0)) == 0.0, "overlap clearance is 0"),
        (seg_rect((5, 9), (1, 2)) == (1, 2, 5, 9), "seg_rect normalises"),
    ]
    for ok, name in checks:
        fails += not ok
        print(f"  {'OK  ' if ok else 'FAIL'} {name:34s}")

    print(f"test_geometry: {'PASS' if not fails else f'FAIL ({fails})'}")
    return fails == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
