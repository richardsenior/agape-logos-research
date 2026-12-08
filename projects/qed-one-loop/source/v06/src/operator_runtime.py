from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .common import canonical_json_bytes, sha256_bytes


@dataclass(frozen=True)
class ExecutionPlan:
    plan_type: str
    layer_id: str
    admitted_inputs: tuple[str, ...]
    required_terms: tuple[str, ...]
    environment_witness: str
    plan_id: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PLAN_TYPES = {
    "QED_FULL_ONE_LOOP_TRANSVERSE_VERTEX": (
        "FULL_ONE_LOOP_TRANSVERSE_VERTEX_PLAN",
        (
            "DIRECT_VERTEX_INTEGRAL",
            "SELF_ENERGY",
            "WARD_TAKAHASHI",
            "MOM_Z1_EQUALS_Z2",
            "BALL_CHIU_LONGITUDINAL",
            "EIGHT_TRANSVERSE_TENSORS",
            "PV_AND_QUADRATURE_CONVERGENCE",
        ),
    ),
    "QED_EXTERNAL_ZETA_LAYER_HOLDOUT": (
        "EXTERNAL_ZETA_LAYER_HOLDOUT_PLAN",
        (
            "EXTERNAL_ODLYZKO_ZERO_BLOCKS_37_84",
            "MATCHED_CONTROL_FRAMES",
            "FRAME_FREEZE_BEFORE_QED_TARGETS",
            "ISOLATED_BLIND_PREDICTOR",
            "NATIVE_HODGE_CONTROL",
            "NO_REORDERING_AFTER_UNBLIND",
        ),
    ),
}


def compile_execution_plan(layer: dict[str, Any], environment_witness: str) -> ExecutionPlan:
    layer_id = str(layer["layer_id"])
    if layer_id not in PLAN_TYPES:
        raise ValueError(f"unsupported layer: {layer_id}")
    plan_type, required = PLAN_TYPES[layer_id]
    preimage = {
        "plan_type": plan_type,
        "layer_id": layer_id,
        "admitted_inputs": tuple(str(value) for value in layer.get("components", [])),
        "required_terms": tuple(required),
        "environment_witness": str(environment_witness),
    }
    return ExecutionPlan(plan_id=sha256_bytes(canonical_json_bytes(preimage)), **preimage)


def validate_execution_plan(plan: ExecutionPlan) -> None:
    if len(plan.plan_id) != 64:
        raise ValueError("invalid plan witness")
    if plan.plan_type == "FULL_ONE_LOOP_TRANSVERSE_VERTEX_PLAN":
        required = {"WARD_TAKAHASHI", "EIGHT_TRANSVERSE_TENSORS", "MOM_Z1_EQUALS_Z2"}
        if not required.issubset(plan.required_terms):
            raise ValueError("one-loop plan is missing a mandatory identity")
    if plan.plan_type == "EXTERNAL_ZETA_LAYER_HOLDOUT_PLAN":
        required = {"MATCHED_CONTROL_FRAMES", "NO_REORDERING_AFTER_UNBLIND", "NATIVE_HODGE_CONTROL"}
        if not required.issubset(plan.required_terms):
            raise ValueError("zeta test must include matched controls and native semantics")


def execution_receipt(
    plan: ExecutionPlan,
    output_witness: str,
    status: str,
    metrics: dict[str, Any],
) -> dict[str, Any]:
    validate_execution_plan(plan)
    payload = {
        "schema": "RELATIONAL_QED_V0_6_EXECUTION_RECEIPT",
        "plan_id": plan.plan_id,
        "plan_type": plan.plan_type,
        "layer_id": plan.layer_id,
        "environment_witness": plan.environment_witness,
        "output_witness": output_witness,
        "status": status,
        "metrics": metrics,
    }
    payload["receipt_witness"] = sha256_bytes(canonical_json_bytes(payload))
    return payload
