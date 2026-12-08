from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def config() -> dict[str, object]:
    return json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def protocol_result(config: dict[str, object]) -> dict[str, object]:
    from mrk_core.experiment import run_protocol

    return run_protocol(config)
