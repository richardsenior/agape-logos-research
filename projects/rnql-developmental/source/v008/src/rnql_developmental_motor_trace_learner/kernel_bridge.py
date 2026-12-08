"""Bridge the discovered action algebra to the frozen relational kernel."""
from __future__ import annotations

from relational_kernel.compiler import Compiler, Decompiler
from relational_kernel.contracts import FiniteLayerContract
from relational_kernel.ledger import ExactLedger
from relational_kernel.model import Event, History, Port
from relational_kernel.runtime import AppendOnlyRuntime

from .model import MotorTraceModel


LAYER = "continuous-motor-action-algebra-v0.8"


def _readback(history: History) -> object:
    if not history.events:
        raise ValueError("algebra history must contain a commit event")
    body = history.events[-1].payload.get("token_body")
    if body is None:
        raise ValueError("terminal event does not expose token_body")
    return body


def _history(label: str, order: tuple[str, ...], token_body: dict[str, object]) -> History:
    ports = [Port(LAYER, f"{label}:P{index}") for index in range(len(order) + 2)]
    events = []
    for index, action in enumerate(order):
        events.append(
            Event(
                action=action,
                source=ports[index],
                target=ports[index + 1],
                payload={"audit_index": index, "history": label},
            )
        )
    events.append(
        Event(
            action="COMMIT_ALGEBRA",
            source=ports[-2],
            target=ports[-1],
            payload={"token_body": token_body},
        )
    )
    return History(initial_port=ports[0], events=tuple(events), label=label)


def build_kernel_witness(model: MotorTraceModel) -> dict[str, object]:
    token_body = {
        "state_count": model.algebra.state_count,
        "primitive_count": len(model.algebra.primitive_action_ids),
        "internal_generator_depths": tuple(item.depth for item in model.algebra.derived_generators),
        "normal_form_count": model.algebra.normal_form_count,
        "noncommutative": model.algebra.ab_ba_different_states > 0,
    }
    histories = (
        _history(
            "MOTOR_FIRST",
            ("SEGMENT_TRACE", "BUILD_QUOTIENT", "DERIVE_P5", "DERIVE_P7", "VERIFY_NORMAL_FORM"),
            token_body,
        ),
        _history(
            "ALGEBRA_FIRST",
            ("BUILD_QUOTIENT", "SEGMENT_TRACE", "VERIFY_NORMAL_FORM", "DERIVE_P5", "DERIVE_P7"),
            token_body,
        ),
    )
    contract = FiniteLayerContract(
        contract_id="RNQL_CONTINUOUS_MOTOR_ALGEBRA",
        version="0.8",
        layer=LAYER,
        legal_actions=(
            "SEGMENT_TRACE",
            "BUILD_QUOTIENT",
            "DERIVE_P5",
            "DERIVE_P7",
            "VERIFY_NORMAL_FORM",
            "COMMIT_ALGEBRA",
        ),
        readback_id="TERMINAL_ALGEBRA_BODY",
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
        action="COMMIT_DISCOVERED_ACTION_ALGEBRA",
        payload={"token_id": compiled[0].token.token_id},
        ledger=ExactLedger({"registered_histories": 2, "compiled_token": -2}),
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
