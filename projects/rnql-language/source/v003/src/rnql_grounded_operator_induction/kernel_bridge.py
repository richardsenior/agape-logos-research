"""Compile alternative evidence-order histories through unchanged kernel v0.1."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Iterable

from relational_kernel.compiler import Compiler, Decompiler
from relational_kernel.contracts import FiniteLayerContract
from relational_kernel.model import Event, History, Port

LAYER = "RNQL_GROUNDED_OPERATOR_LAYER_v0.3"
SOURCE = Port(LAYER, "grounding_evidence")
TARGET = Port(LAYER, "grounded_sense")


def _readback(history: History) -> object:
    if not history.events:
        raise ValueError("grounding history must contain one event")
    return history.events[-1].payload["grounded_body"]


CONTRACT = FiniteLayerContract(
    contract_id="RNQL_GROUNDED_OPERATOR_INDUCTION",
    version="0.3",
    layer=LAYER,
    legal_actions=("ground_lexical_sense",),
    readback_id="canonical_grounded_sense",
    readback_spec={
        "visible": "sense, operator, lane decisions and final status",
        "hidden": "order in which D,T,C,W evidence was checked",
    },
    readback=_readback,
)
COMPILER = Compiler(CONTRACT)


def grounding_history(
    grounded_body: Mapping[str, object],
    *,
    evidence_order: tuple[str, ...],
) -> History:
    return History(
        initial_port=SOURCE,
        events=(
            Event(
                action="ground_lexical_sense",
                source=SOURCE,
                target=TARGET,
                payload={
                    "evidence_order": list(evidence_order),
                    "grounded_body": grounded_body,
                },
            ),
        ),
        label="->".join(evidence_order),
    )


def compile_evidence_orders(
    grounded_body: Mapping[str, object],
    orders: Iterable[tuple[str, ...]] = (("D", "T", "C", "W"), ("W", "C", "T", "D")),
) -> dict[str, object]:
    decompiler = Decompiler(COMPILER)
    compiled = tuple(
        decompiler.register(grounding_history(grounded_body, evidence_order=order))
        for order in orders
    )
    token_ids = {item.token.token_id for item in compiled}
    fiber = decompiler.decompile(compiled[0].token)
    return {
        "history_count": len(compiled),
        "token_count": len(token_ids),
        "token_id": compiled[0].token.token_id,
        "imprints": [item.imprint.ordered_imprint for item in compiled],
        "fiber_size": len(fiber.histories),
    }
