"""Consume exact v0.2.1 cross-corpus evidence for one sense rule."""
from __future__ import annotations

import json
from importlib import resources
from pathlib import Path
from typing import Any

from .model import LaneResult, LexicalSenseRule, Status


def load_dependency_evidence(path: str | Path | None = None) -> dict[str, Any]:
    if path is None:
        text = resources.files("rnql_grounded_operator_induction.data").joinpath(
            "dependency_evidence.json"
        ).read_text(encoding="utf-8")
        return json.loads(text)
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate_dependency_lane(
    rule: LexicalSenseRule,
    evidence: dict[str, Any] | None = None,
) -> LaneResult:
    payload = evidence or load_dependency_evidence()
    row = next((item for item in payload["decisions"] if item["sense_id"] == rule.sense_id), None)
    if row is None:
        return LaneResult(
            lane="D",
            status=Status.BLOCK,
            reason="SENSE_RULE_NOT_PRESENT_IN_FROZEN_EVIDENCE",
            evidence={"sense_id": rule.sense_id},
        )
    return LaneResult(
        lane="D",
        status=Status(row["status"]),
        reason=row["reason"],
        evidence={
            "candidate": row["candidate"],
            "candidate_present_in_all_required_splits": row[
                "candidate_present_in_all_required_splits"
            ],
            "positive_overlap": row["positive_overlap"],
            "dominance": row["dominance"],
            "scores": row["scores"],
            "source_evidence_id": payload["evidence_id"],
        },
    )
