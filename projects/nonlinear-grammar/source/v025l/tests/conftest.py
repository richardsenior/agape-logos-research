from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def operad_config() -> dict[str, object]:
    return json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def sheaf_config(operad_config: dict[str, object]) -> dict[str, object]:
    """Historical v0.25K view retained for inherited regression tests."""
    from mrk_core.operad_experiment import _inherit_v0_25K_config

    return _inherit_v0_25K_config(operad_config)  # type: ignore[arg-type]


@pytest.fixture(scope="session")
def config(sheaf_config: dict[str, object]) -> dict[str, object]:
    """Historical v0.25J view retained for inherited regression tests."""
    from mrk_core.sheaf_experiment import inherited_v0_25J_config

    return inherited_v0_25J_config(sheaf_config)  # type: ignore[arg-type]


@pytest.fixture(scope="session")
def operad_result(operad_config: dict[str, object]) -> dict[str, object]:
    """Run the full newest stack once; older fixtures are inherited views."""
    from mrk_core.operad_experiment import run_protocol

    return run_protocol(operad_config)  # type: ignore[arg-type]


@pytest.fixture(scope="session")
def sheaf_result(operad_result: dict[str, object]) -> dict[str, object]:
    return operad_result["v0_25K_anchor"]  # type: ignore[return-value]


@pytest.fixture(scope="session")
def decoder_result(sheaf_result: dict[str, object]) -> dict[str, object]:
    return sheaf_result["v0_25J_anchor"]  # type: ignore[return-value]


@pytest.fixture(scope="session")
def p2p_result(decoder_result: dict[str, object]) -> dict[str, object]:
    return decoder_result["v0_25I_anchor"]  # type: ignore[return-value]


@pytest.fixture(scope="session")
def multi_result(p2p_result: dict[str, object]) -> dict[str, object]:
    return p2p_result["v0_25H_anchor"]  # type: ignore[return-value]


@pytest.fixture(scope="session")
def adaptive_result(multi_result: dict[str, object]) -> dict[str, object]:
    return multi_result["v0_25G_anchor"]  # type: ignore[return-value]


@pytest.fixture(scope="session")
def protocol_result(adaptive_result: dict[str, object]) -> dict[str, object]:
    return adaptive_result["finite_resolution_anchor"]  # type: ignore[return-value]
