"""Load the unchanged formal operator registry and the v0.3 sense protocol."""
from __future__ import annotations

import json
from importlib import resources
from pathlib import Path
from typing import Any

from .model import FormalOperator, LexicalSenseRule, Signature


def _json_resource(package: str, name: str) -> dict[str, Any]:
    return json.loads(resources.files(package).joinpath(name).read_text(encoding="utf-8"))


def load_formal_operators() -> tuple[FormalOperator, ...]:
    raw = _json_resource(
        "relational_native_query_language.data",
        "formal_operator_registry.json",
    )
    return tuple(
        FormalOperator(
            operator_id=item["operator_id"],
            prime=int(item["prime"]),
            signature=Signature.parse(item["signature"]),
            structural_role=item["structural_role"],
            canonical_pl=item["canonical_pl"],
            canonical_en=item["canonical_en"],
        )
        for item in raw["operators"]
    )


def load_protocol(path: str | Path | None = None) -> dict[str, Any]:
    if path is None:
        return _json_resource(
            "rnql_grounded_operator_induction.data",
            "grounding_protocol.json",
        )
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_sense_rules(path: str | Path | None = None) -> tuple[LexicalSenseRule, ...]:
    raw = load_protocol(path)
    return tuple(
        LexicalSenseRule(
            sense_id=item["sense_id"],
            language=item["language"],
            lemma=item["lemma"],
            upos=item["upos"],
            operator_id=item["operator_id"],
            frame_id=item["frame_id"],
            signature=Signature(item["input_type"], item["output_type"]),
            anchors=tuple(tuple(pair) for pair in item["anchors"]),
            contrasts=tuple(tuple(pair) for pair in item["contrasts"]),
            contrast_contract=item["contrast_contract"],
        )
        for item in raw["sense_rules"]
    )


def operator_map() -> dict[str, FormalOperator]:
    return {item.operator_id: item for item in load_formal_operators()}
