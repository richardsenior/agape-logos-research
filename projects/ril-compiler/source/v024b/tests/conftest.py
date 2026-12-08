from __future__ import annotations

from pathlib import Path
import json

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_json(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def compiled():
    names = [
        "formal_reference_d4",
        "formal_opaque_exact",
        "formal_opaque_near_miss",
        "eeg_source",
        "protein_target",
        "water_target",
    ]
    return {name: load_json(f"compiled/{name}.compiled.json") for name in names}


@pytest.fixture(scope="session")
def results():
    names = [
        "summary",
        "gate_summary",
        "control_summary",
        "obligation_summary",
        "formal_blind_audit",
        "runtime_conformance",
        "empirical_transfer",
        "protocol_verification",
        "schema_bisimulation",
        "compiler_receipts",
        "compiler_negative_controls",
    ]
    return {name: load_json(f"results/{name}.json") for name in names}
