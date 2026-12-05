"""
Run every test module. A module that cannot even be imported is a failure.

  python tests/run_tests.py

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

MODULES = ["test_report", "test_geometry", "test_figure_audit",
           "test_print_layout", "test_pdf_fonts"]


def main():
    results = []
    for name in MODULES:
        try:
            mod = importlib.import_module(name)
            ok = bool(mod.run())
        except Exception as exc:                       # import or run failure
            print(f"{name}: FAIL ({type(exc).__name__}: {exc})")
            ok = False
        results.append((name, ok))
        print()

    print("= summary =")
    for name, ok in results:
        print(f"  {'OK  ' if ok else 'FAIL'} {name}")
    passed = sum(1 for _, ok in results if ok)
    allok = passed == len(results) and bool(results)
    print(f"  RESULT: {'PASS' if allok else 'FAIL'} "
          f"({passed}/{len(results)} module(s))")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
