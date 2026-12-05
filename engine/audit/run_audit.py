"""Run the edgepublish_audit CLI from this folder, also under python -I."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edgepublish_audit.cli import main  # noqa: E402

if __name__ == '__main__':
    sys.exit(main())
