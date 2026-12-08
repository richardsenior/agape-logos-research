"""Derive exact dependency evidence from the v0.2.1 profile artifact.

The full profile dump is an external, license-bound artifact.  This module
streams only the lexemes declared by the frozen v0.3 protocol and emits exact
aggregate evidence.  It never copies raw CoNLL-U sentences into the release.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
import gzip
import hashlib
import io
import json
from pathlib import Path
from typing import Any, Iterable
import zipfile

from .canonical import canonical_digest
from .registry import load_sense_rules

PROFILE_MEMBER_SUFFIX = "lexeme_profiles.jsonl.gz"
REQUIRED_CHANNELS = ("structural", "lexical_roles")
REQUIRED_SPLITS = ("pdb_test", "pud_holdout")


def _fraction(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def histogram_intersection(left: Counter[str], right: Counter[str]) -> Fraction:
    total_left = sum(left.values())
    total_right = sum(right.values())
    if total_left <= 0 or total_right <= 0:
        return Fraction()
    keys = set(left) | set(right)
    return sum(
        (
            min(
                Fraction(left.get(key, 0), total_left),
                Fraction(right.get(key, 0), total_right),
            )
            for key in keys
        ),
        Fraction(),
    )


def _profile_keys() -> set[tuple[str, str]]:
    wanted: set[tuple[str, str]] = set()
    for rule in load_sense_rules():
        wanted.add((rule.lemma, rule.upos))
        wanted.update(rule.anchors)
        wanted.update(rule.contrasts)
    return wanted


def _load_selected_profiles(artifacts_zip: str | Path) -> tuple[dict[tuple[str, str, str], dict[str, Any]], str]:
    archive_path = Path(artifacts_zip)
    archive_sha = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    wanted = _profile_keys()
    selected: dict[tuple[str, str, str], dict[str, Any]] = {}
    with zipfile.ZipFile(archive_path) as archive:
        members = [name for name in archive.namelist() if name.endswith(PROFILE_MEMBER_SUFFIX)]
        if len(members) != 1:
            raise ValueError(f"expected exactly one {PROFILE_MEMBER_SUFFIX}, found {members!r}")
        compressed = archive.read(members[0])
    with gzip.open(io.BytesIO(compressed), "rt", encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            key = (item["lemma"], item["upos"])
            if key in wanted:
                selected[(item["split"], item["lemma"], item["upos"])] = item
    return selected, archive_sha


def _merged_anchor(profiles: dict[tuple[str, str, str], dict[str, Any]], anchors: Iterable[tuple[str, str]], channel: str) -> Counter[str]:
    merged: Counter[str] = Counter()
    for lemma, upos in anchors:
        item = profiles.get(("train", lemma, upos))
        if item is not None:
            merged.update(dict(item["channels"][channel]))
    return merged


def _score_item(
    profiles: dict[tuple[str, str, str], dict[str, Any]],
    prototype: Counter[str],
    *,
    split: str,
    lemma: str,
    upos: str,
    channel: str,
    role: str,
) -> dict[str, Any]:
    item = profiles.get((split, lemma, upos))
    if item is None:
        return {
            "key": f"{lemma}::{upos}",
            "split": split,
            "channel": channel,
            "role": role,
            "present": False,
            "occurrences": 0,
            "score": _fraction(Fraction()),
        }
    score = histogram_intersection(prototype, Counter(dict(item["channels"][channel])))
    return {
        "key": f"{lemma}::{upos}",
        "split": split,
        "channel": channel,
        "role": role,
        "present": True,
        "occurrences": int(item["occurrences"]),
        "score": _fraction(score),
    }


def build_dependency_evidence(
    artifacts_zip: str | Path,
    *,
    result_json: str | Path | None = None,
) -> dict[str, Any]:
    profiles, archive_sha = _load_selected_profiles(artifacts_zip)
    result_sha = None
    result_status = None
    if result_json is not None:
        result_path = Path(result_json)
        result_sha = hashlib.sha256(result_path.read_bytes()).hexdigest()
        result_status = json.loads(result_path.read_text(encoding="utf-8"))["status"]
        if result_status != "PASS":
            raise ValueError("v0.2.1 result must have status PASS")

    decisions: list[dict[str, Any]] = []
    for rule in load_sense_rules():
        rows: list[dict[str, Any]] = []
        dominance: dict[str, dict[str, bool]] = {}
        positive_seen = False
        candidate_all_splits = True
        for channel in REQUIRED_CHANNELS:
            prototype = _merged_anchor(profiles, rule.anchors, channel)
            for split in REQUIRED_SPLITS:
                candidate = _score_item(
                    profiles,
                    prototype,
                    split=split,
                    lemma=rule.lemma,
                    upos=rule.upos,
                    channel=channel,
                    role="candidate",
                )
                rows.append(candidate)
                candidate_all_splits = candidate_all_splits and bool(candidate["present"])
                candidate_score = Fraction(
                    candidate["score"]["numerator"],
                    candidate["score"]["denominator"],
                )
                positive_seen = positive_seen or candidate_score > 0
                control_rows = []
                for lemma, upos in rule.contrasts:
                    control = _score_item(
                        profiles,
                        prototype,
                        split=split,
                        lemma=lemma,
                        upos=upos,
                        channel=channel,
                        role="contrast",
                    )
                    rows.append(control)
                    if control["present"]:
                        control_rows.append(control)
                control_scores = [
                    Fraction(row["score"]["numerator"], row["score"]["denominator"])
                    for row in control_rows
                ]
                dominance.setdefault(split, {})[channel] = bool(control_scores) and all(
                    candidate_score > score for score in control_scores
                )
        pass_condition = candidate_all_splits and positive_seen and all(
            dominance.get(split, {}).get(channel, False)
            for split in REQUIRED_SPLITS
            for channel in REQUIRED_CHANNELS
        )
        if pass_condition:
            status = "PASS"
            reason = "CROSS_CORPUS_CONTRAST_DOMINANCE"
        elif not positive_seen:
            status = "BLOCK"
            reason = "NO_POSITIVE_DEPENDENCY_OVERLAP"
        else:
            status = "ROUTE"
            reason = "POSITIVE_BUT_NONUNIQUE_OR_INCOMPLETE_DEPENDENCY_EVIDENCE"
        decisions.append(
            {
                "sense_id": rule.sense_id,
                "operator_id": rule.operator_id,
                "candidate": rule.key,
                "status": status,
                "reason": reason,
                "candidate_present_in_all_required_splits": candidate_all_splits,
                "positive_overlap": positive_seen,
                "dominance": dominance,
                "scores": rows,
            }
        )

    payload = {
        "schema": "rnql-grounded-dependency-evidence/v0.3",
        "study_class": "RETROSPECTIVE_DERIVATION_FROM_FROZEN_V0_2_1_ARTIFACTS",
        "source": {
            "artifacts_zip_sha256": archive_sha,
            "result_json_sha256": result_sha,
            "result_status": result_status,
            "full_profile_dump_bundled": False,
        },
        "required_splits": list(REQUIRED_SPLITS),
        "required_channels": list(REQUIRED_CHANNELS),
        "decisions": decisions,
    }
    payload["evidence_id"] = canonical_digest(payload)
    return payload
