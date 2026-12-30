"""Discover and run the specification verification suite."""
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
SUITE = unittest.defaultTestLoader.discover(
    str(HERE / "validation"), pattern="test_*.py", top_level_dir=str(HERE.parent),
)

if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(SUITE)
    raise SystemExit(not result.wasSuccessful())
