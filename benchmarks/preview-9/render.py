# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Reproduce the published Preview 9 build charts."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from fixtures import main  # noqa: E402

if __name__ == "__main__":
    main(HERE, revision=9, epoch="1798416000", linux=False)
