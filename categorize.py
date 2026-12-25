"""One-command entry point for Story 1.

From the extracted project folder:

    python categorize.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from transaction_categorizer.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
