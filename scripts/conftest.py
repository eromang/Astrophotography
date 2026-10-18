"""pytest bootstrap for scripts/.

Single job: put scripts/ on sys.path once, so every test_*.py can import the
module it sits next to. Most test files already do their own
sys.path.insert; that stays (it is idempotent). Three do not
(test_find_background, test_nxt_advisor, test_star_halos) and until now relied
on pytest's default rootdir insertion.
"""
import sys
from pathlib import Path

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
