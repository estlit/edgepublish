"""
Cases for the common result structure.

The rule under test: a verification that did not happen is a failure. An
auditor that returns an empty report, and an aggregate with no auditors, must
both come out FAIL.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from edgepublish_audit.report import Report, merge


def _row(name, ok):
    print(f"  {'OK  ' if ok else 'FAIL'} {name}")
    return ok


def run():
    fails = 0
    print("test_report")

    fails += not _row("an empty report fails", Report("x").ok is False)

    r = Report("x").passed("a").passed("b")
    fails += not _row("all-pass report passes", r.ok is True)

    r = Report("x").passed("a").failed("b", "why")
    fails += not _row("one failure fails the report", r.ok is False)
    fails += not _row("n_failed counts one", r.n_failed == 1)

    fails += not _row("merge of nothing fails", merge("top", []).ok is False)

    good, bad = Report("g").passed("a"), Report("b").failed("a")
    fails += not _row("a sub-failure fails the aggregate",
                      merge("top", [good, bad]).ok is False)
    fails += not _row("all-pass subs pass the aggregate",
                      merge("top", [good, Report("h").passed("a")]).ok is True)

    folded = Report("top").extend(bad)
    fails += not _row("extend keeps the failure",
                      folded.ok is False
                      and folded.checks[0][0] == "b/a")

    print(f"test_report: {'PASS' if not fails else f'FAIL ({fails})'}")
    return fails == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
