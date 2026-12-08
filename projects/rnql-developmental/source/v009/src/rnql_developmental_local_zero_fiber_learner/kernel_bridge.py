"""Compile two derivation orders to one frozen-kernel token."""
from __future__ import annotations

from relational_kernel.compiler import Compiler, Decompiler
from relational_kernel.contracts import FiniteLayerContract
from relational_kernel.ledger import ExactLedger
from relational_kernel.model import Event, History, Port
from relational_kernel.runtime import AppendOnlyRuntime

from .model import LearnedModel

LAYER = "developmental-local-zero-fiber-v0.9"


def _readback(history: History) -> object:
    if not history.events:
        raise ValueError("history must end with a commit")
    body = history.events[-1].payload.get("token_body")
    if body is None:
        raise ValueError("terminal event does not expose token_body")
    return body


def _history(label: str, order: tuple[str, ...], token_body: dict[str, object]) -> History:
    ports = tuple(Port(LAYER, f"{label}:P{index}") for index in range(len(order) + 2))
    events = tuple(
        Event(
            action=action,
            source=ports[index],
            target=ports[index + 1],
            payload={"audit_index": index, "history": label},
        )
        for index, action in enumerate(order)
    ) + (
        Event(
            action="COMMIT_LOCAL_ZERO_FIBER_MODEL",
            source=ports[-2],
            target=ports[-1],
            payload={"token_body": token_body},
        ),
    )
    return History(initial_port=ports[0], events=events, label=label)


def build_kernel_witness(model: LearnedModel) -> dict[str, object]:
    token_body = {
        "local_zero_count": model.segmentation.zero_cell_count,
        "shared_rest_point": model.segmentation.common_rest_point_found,
        "coarse_action_count": len(model.split.coarse_actions),
        "fiber_returns": model.split.split_periods,
        "observed_state_count": model.atlas.observed_state_count,
        "full_state_count": model.atlas.full_state_count,
        "missing_state_count": len(model.atlas.missing_coordinates),
        "context_rule_count": len(model.contextual_action.rules),
        "observer_interaction_order": model.chart.interaction_order,
    }
    histories = (
        _history(
            "GEOMETRY_FIRST",
            (
                "SEGMENT_BY_LOCAL_CURVATURE",
                "COMMIT_LOCAL_ZERO_CELLS",
                "BUILD_STATE_QUOTIENT",
                "SPLIT_RELATION_FIBER",
                "COMPLETE_PARTIAL_ATLAS",
            ),
            token_body,
        ),
        _history(
            "PREDICTION_FIRST",
            (
                "BUILD_STATE_QUOTIENT",
                "SEGMENT_BY_LOCAL_CURVATURE",
                "SPLIT_RELATION_FIBER",
                "COMMIT_LOCAL_ZERO_CELLS",
                "COMPLETE_PARTIAL_ATLAS",
            ),
            token_body,
        ),
    )
    legal_actions = tuple(sorted({event.action for history in histories for event in history.events}))
    contract = FiniteLayerContract(
        contract_id="RNQL_LOCAL_ZERO_FIBER_MODEL",
        version="0.9",
        layer=LAYER,
        legal_actions=legal_actions,
        readback_id="TERMINAL_LOCAL_ZERO_FIBER_BODY",
        readback_spec={"source": "terminal_event.token_body"},
        readback=_readback,
    )
    compiler = Compiler(contract)
    decompiler = Decompiler(compiler)
    compiled = decompiler.register_many(histories)
    token_ids = {item.token.token_id for item in compiled}
    imprint_ids = {item.imprint.ordered_imprint for item in compiled}
    fiber = decompiler.decompile(compiled[0].token)

    runtime = AppendOnlyRuntime(Port(LAYER, "RUNTIME_START"))
    runtime.commit(
        input_port=runtime.current_port,
        output_port=Port(LAYER, "RUNTIME_COMMITTED"),
        action="COMMIT_DISCOVERED_LOCAL_ZERO_FIBER_MODEL",
        payload={"token_id": compiled[0].token.token_id},
        ledger=ExactLedger({"registered_histories": 2, "compiled_token_readbacks": -2}),
    )
    return {
        "history_count": len(histories),
        "token_count": len(token_ids),
        "imprint_count": len(imprint_ids),
        "fiber_size": len(fiber.histories),
        "runtime_verified": runtime.verify(),
        "runtime_ledger_closed": runtime.records[0].ledger.is_closed,
        "token_id": compiled[0].token.token_id,
    }


__all__ = ["build_kernel_witness"]
