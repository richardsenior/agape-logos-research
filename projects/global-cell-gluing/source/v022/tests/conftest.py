import sys
from pathlib import Path
import json
import pytest

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

@pytest.fixture(scope="session")
def summary():
    root=Path(__file__).resolve().parents[1]
    return json.loads((root/"outputs/default_run/summary.json").read_text(encoding="utf-8"))
