# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Reproduce the Preview 9 evidence charts from the samples in this directory."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from evidence import main  # noqa: E402

if __name__ == "__main__":
    main(
        HERE,
        revision=9,
        epoch="1798416000",
        # The ten-project comparison has not been repeated for Preview 9 on Linux.
        projects_from=(7, HERE.parent / "preview-7/ci/linux-amd64-retained.json"),
    )
