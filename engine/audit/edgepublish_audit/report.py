"""
Common result structure for every EdgePublish auditor.

Rule: a report with no checks is a FAILURE, not a pass. An auditor that could
not run (missing file, missing colour profile, no target) must say so as a
failed check instead of returning quietly.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""


class Report:
    """Ordered list of (label, ok, detail) for one auditor."""

    def __init__(self, name):
        self.name = name
        self.checks = []

    def add(self, label, ok, detail=""):
        self.checks.append((str(label), bool(ok), str(detail)))
        return self

    def passed(self, label, detail=""):
        return self.add(label, True, detail)

    def failed(self, label, detail=""):
        return self.add(label, False, detail)

    @property
    def ok(self):
        # No check performed is not a pass.
        return bool(self.checks) and all(c[1] for c in self.checks)

    @property
    def n_failed(self):
        return sum(1 for _, ok, _ in self.checks if not ok)

    def extend(self, other):
        """Fold another report in, keeping its labels namespaced."""
        for label, ok, detail in other.checks:
            self.add(f"{other.name}/{label}", ok, detail)
        return self

    def show(self, indent="  ", width=30):
        print(f"= {self.name} =")
        if not self.checks:
            print(f"{indent}FAIL {'no check performed':{width}s} "
                  f"auditor produced no result")
        for label, ok, detail in self.checks:
            print(f"{indent}{'OK  ' if ok else 'FAIL'} {label:{width}s} {detail}")
        print(f"{indent}RESULT: {'PASS' if self.ok else 'FAIL'}"
              f"{'' if self.ok else f' ({self.n_failed} failed)'}")
        return self.ok


def merge(name, reports):
    """Aggregate several reports. Any sub-failure fails the whole."""
    top = Report(name)
    if not reports:
        top.failed("no auditor ran", "nothing to aggregate")
        return top
    for r in reports:
        top.add(r.name, r.ok,
                "pass" if r.ok else f"{r.n_failed} failed check(s)")
    return top
