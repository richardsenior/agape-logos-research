"""Audit the v0.2 blocked report without reinterpreting scientific metrics."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any


def feature_neighbour_lemma(feature: str) -> str | None:
    """Extract the *whole* neighbour lemma from a known lexical feature."""
    if feature.startswith(("PREV:", "NEXT:")):
        parts = feature.split(":", 2)
        return parts[2] if len(parts) == 3 else None
    if feature.startswith("IN:") and ":HEAD=" in feature and ":HEAD_UPOS=" in feature:
        return feature.split(":HEAD=", 1)[1].rsplit(":HEAD_UPOS=", 1)[0]
    if feature.startswith("OUT:") and ":CHILD=" in feature and ":CHILD_UPOS=" in feature:
        return feature.split(":CHILD=", 1)[1].rsplit(":CHILD_UPOS=", 1)[0]
    return None


def split_legacy_finding(finding: str) -> tuple[str, str, str] | None:
    if "::" not in finding:
        return None
    lemma, tail = finding.split("::", 1)
    if ":" not in tail:
        return None
    upos, feature = tail.split(":", 1)
    return lemma, upos, feature


def classify_legacy_finding(finding: str) -> dict[str, str]:
    parsed = split_legacy_finding(finding)
    if parsed is None:
        return {"finding": finding, "classification": "UNPARSED"}
    lemma, upos, feature = parsed
    neighbour = feature_neighbour_lemma(feature)
    if neighbour is None:
        classification = "UNPARSED_FEATURE"
    elif neighbour == lemma:
        classification = "DIRECT_SELF_LABEL_LEAKAGE"
    elif neighbour.startswith(lemma) or lemma.startswith(neighbour):
        classification = "PREFIX_COLLISION_FALSE_POSITIVE"
    else:
        classification = "NON_SELF_LEXICAL_NEIGHBOUR"
    return {
        "finding": finding,
        "target_lemma": lemma,
        "target_upos": upos,
        "neighbour_lemma": neighbour or "",
        "classification": classification,
    }


def audit_blocked_report(path: str | Path) -> dict[str, Any]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    findings = [classify_legacy_finding(item) for item in raw.get("leakage", [])]
    counts = Counter(item["classification"] for item in findings)
    return {
        "schema": "rnql-dependency-v0.2-blocked-report-audit/v0.2.1",
        "parent_status": raw.get("status"),
        "parent_reason": raw.get("reason"),
        "parent_scientific_metrics": raw.get("scientific_metrics"),
        "reported_findings": len(findings),
        "unique_reported_findings": len(set(raw.get("leakage", []))),
        "classification_counts": dict(sorted(counts.items())),
        "all_reported_findings_are_prefix_collisions": (
            bool(findings)
            and counts == {"PREFIX_COLLISION_FALSE_POSITIVE": len(findings)}
        ),
        "findings": findings,
    }
