"""Preregistered experiment runner."""
from __future__ import annotations

import json
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping

from .anchors import diagnose_anchors
from .artifacts import export_scientific_artifacts
from .conllu import corpus_stats, parse_conllu_file
from .exact import canonical_json_bytes, fraction_json, sha256_bytes
from .factorization import FeaturePrimeCodebook
from .gauge import hash_lemma_map, rename_sentences
from .grounding import inherited_domain_frontier, semantic_promotion_gate
from .kernel_bridge import compile_derivations
from .legacy import audit_blocked_report
from .model import DependencyProfile, EvaluationSummary, LexemeKey, Status
from .profiles import ProfileBuilder, ProfilePolicy, audit_target_leakage
from .retrieval import evaluate_retrieval, stratify
from .sources import (
    AcquisitionLockCheck,
    SourceCheck,
    load_registry,
    preflight,
    verify_acquisition_manifest,
)


def _profile_data(profile: DependencyProfile) -> dict[str, Any]:
    return {
        "key": profile.key.canonical,
        "occurrences": profile.occurrences,
        "structural": profile.structural,
        "lexical_roles": profile.lexical_roles,
        "adjacency": profile.adjacency,
        "morphology": profile.morphology,
    }


def profile_digest(profiles: Mapping[LexemeKey, DependencyProfile]) -> str:
    return sha256_bytes(canonical_json_bytes([
        _profile_data(profiles[key]) for key in sorted(profiles)
    ]))


def _summary_data(summary: EvaluationSummary, *, include_records: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = {
        "status": summary.status,
        "channel": summary.channel,
        "evaluated_query_keys": summary.query_keys,
        "holdout_keys": summary.holdout_keys,
        "candidate_keys": summary.candidate_keys,
        "key_coverage": fraction_json(summary.key_coverage),
        "holdout_occurrences": summary.holdout_occurrences,
        "evaluated_occurrences": summary.evaluated_occurrences,
        "occurrence_coverage": fraction_json(summary.occurrence_coverage),
        "unique_top1": summary.unique_top1,
        "tied_top1": summary.tied_top1,
        "mrr_lower": fraction_json(summary.mrr_lower),
        "mrr_upper": fraction_json(summary.mrr_upper),
        "occurrence_bins": stratify(summary),
    }
    if include_records:
        data["records"] = [
            {
                "query": record.query.canonical,
                "occurrences": record.occurrences,
                "candidates": record.candidates,
                "best_rank": record.best_rank,
                "worst_rank": record.worst_rank,
                "score": fraction_json(record.score),
            }
            for record in summary.records
        ]
    return data


def _checks_data(checks: tuple[SourceCheck, ...]) -> list[dict[str, Any]]:
    return [
        {
            "source_id": check.source_id,
            "path": check.path,
            "status": check.status,
            "reason": check.reason,
            "sha256": check.sha256,
            "sentences": check.sentences,
            "syntactic_words": check.syntactic_words,
        }
        for check in checks
    ]



def _source_lock_data(check: AcquisitionLockCheck) -> dict[str, Any]:
    return {
        "status": check.status,
        "reason": check.reason,
        "manifest_path": check.manifest_path,
        "manifest_sha256": check.manifest_sha256,
        "registry_digest": check.registry_digest,
        "files": [list(item) for item in check.files],
    }


def _aggregate_equal(left: EvaluationSummary, right: EvaluationSummary) -> bool:
    return (
        left.query_keys == right.query_keys
        and left.holdout_keys == right.holdout_keys
        and left.candidate_keys == right.candidate_keys
        and left.holdout_occurrences == right.holdout_occurrences
        and left.evaluated_occurrences == right.evaluated_occurrences
        and left.unique_top1 == right.unique_top1
        and left.tied_top1 == right.tied_top1
        and left.mrr_lower == right.mrr_lower
        and left.mrr_upper == right.mrr_upper
    )


def run_synthetic_witness() -> dict[str, Any]:
    data_dir = Path(__file__).with_name("data")
    train_sentences = parse_conllu_file(data_dir / "synthetic_train.conllu")
    holdout_sentences = parse_conllu_file(data_dir / "synthetic_holdout.conllu")
    builder = ProfileBuilder()
    train_all = builder.build(train_sentences)
    holdout_all = builder.build(holdout_sentences)
    train = {key: profile for key, profile in train_all.items() if key.upos == "VERB"}
    holdout = {key: profile for key, profile in holdout_all.items() if key.upos == "VERB"}

    structural = evaluate_retrieval(train, holdout, channel="structural")
    adjacency = evaluate_retrieval(train, holdout, channel="adjacency")
    lexical = evaluate_retrieval(train, holdout, channel="lexical_roles")

    reversed_profiles = builder.build(tuple(reversed(train_sentences)))
    sentence_order_invariant = profile_digest(train_all) == profile_digest(reversed_profiles)

    mapping = hash_lemma_map(train_sentences + holdout_sentences)
    gauge_train_all = builder.build(rename_sentences(train_sentences, mapping))
    gauge_holdout_all = builder.build(rename_sentences(holdout_sentences, mapping))
    gauge_train = {key: profile for key, profile in gauge_train_all.items() if key.upos == "VERB"}
    gauge_holdout = {key: profile for key, profile in gauge_holdout_all.items() if key.upos == "VERB"}
    gauge_structural = evaluate_retrieval(gauge_train, gauge_holdout, channel="structural")
    gauge_lexical = evaluate_retrieval(gauge_train, gauge_holdout, channel="lexical_roles")

    leakage = audit_target_leakage(train_all) + audit_target_leakage(holdout_all)
    feature_codebook = FeaturePrimeCodebook.from_profiles(train, channel="structural")
    holdout_ledgers = {
        key.canonical: feature_codebook.encode_profile(profile, channel="structural")
        for key, profile in holdout.items()
    }
    canonical_body = {
        "profile_digest": profile_digest(train),
        "keys": [key.canonical for key in sorted(train)],
        "channel": "structural",
    }
    kernel = compile_derivations(
        canonical_body,
        (
            ("source_sentence_order", profile_digest(train_all)),
            ("reversed_sentence_order", profile_digest(reversed_profiles)),
        ),
    )
    passed = (
        structural.unique_top1 == structural.query_keys == 3
        and adjacency.unique_top1 == 0
        and sentence_order_invariant
        and _aggregate_equal(structural, gauge_structural)
        and _aggregate_equal(lexical, gauge_lexical)
        and not leakage
        and all(ledger.complete for ledger in holdout_ledgers.values())
        and kernel["history_count"] == 2
        and kernel["token_count"] == 1
        and kernel["fiber_size"] == 2
    )
    return {
        "status": Status.PASS if passed else Status.BLOCK,
        "scope": "SYNTHETIC_MECHANICAL_WITNESS__NOT_LEXICAL_DISCOVERY",
        "train": asdict(corpus_stats(train_sentences)),
        "holdout": asdict(corpus_stats(holdout_sentences)),
        "metrics": {
            "structural": _summary_data(structural, include_records=True),
            "lexical_roles": _summary_data(lexical, include_records=True),
            "adjacency": _summary_data(adjacency, include_records=True),
        },
        "factorization": {
            "namespace": feature_codebook.namespace,
            "codebook_id": feature_codebook.codebook_id,
            "feature_count": len(feature_codebook.feature_to_prime),
            "formal_operator_namespace_separate": True,
            "holdout_ledgers": {
                key: {
                    "factors": [list(item) for item in ledger.factors],
                    "unresolved": [list(item) for item in ledger.unresolved],
                    "complete": ledger.complete,
                }
                for key, ledger in sorted(holdout_ledgers.items())
            },
        },
        "kernel_bridge": kernel,
        "controls": {
            "sentence_order_invariant": sentence_order_invariant,
            "global_lemma_gauge_structural_invariant": _aggregate_equal(structural, gauge_structural),
            "global_lemma_gauge_lexical_invariant": _aggregate_equal(lexical, gauge_lexical),
            "direct_target_leakage_findings": list(leakage),
        },
    }


def run_official_example_witness() -> dict[str, Any]:
    path = Path(__file__).with_name("data") / "pdb_official_xcomp_pred_example.conllu"
    sentences = parse_conllu_file(path)
    profiles = ProfileBuilder().build(sentences)
    become = [
        key.canonical
        for key in profiles
        if key.lemma in {"czuć", "zagubiony"}
    ]
    return {
        "status": Status.PASS,
        "scope": "OFFICIAL_DOCUMENTATION_EXAMPLE_PARSER_WITNESS",
        "stats": asdict(corpus_stats(sentences)),
        "selected_profiles": become,
        "sha256": __import__("hashlib").sha256(path.read_bytes()).hexdigest(),
    }


def run_full_experiment(
    data_dir: str | Path,
    *,
    artifact_dir: str | Path | None = None,
    replace_artifacts: bool = False,
) -> dict[str, Any]:
    checks = preflight(data_dir)
    if not all(check.status == Status.PASS for check in checks):
        return {
            "status": Status.BLOCK,
            "reason": "FULL_UD_2_18_SOURCE_PREFLIGHT_FAILED",
            "source_checks": _checks_data(checks),
            "scientific_metrics": None,
        }

    source_lock = verify_acquisition_manifest(data_dir)
    if source_lock.status != Status.PASS:
        return {
            "status": Status.BLOCK,
            "reason": "FULL_UD_2_18_SOURCE_BYTE_LOCK_FAILED",
            "source_checks": _checks_data(checks),
            "source_lock": _source_lock_data(source_lock),
            "scientific_metrics": None,
        }

    base = Path(data_dir)
    specs = {spec.source_id: spec for spec in load_registry()}
    train_sentences = (
        parse_conllu_file(base / specs["PDB_TRAIN"].filename)
        + parse_conllu_file(base / specs["PDB_DEV"].filename)
    )
    pdb_test_sentences = parse_conllu_file(base / specs["PDB_TEST"].filename)
    pud_sentences = parse_conllu_file(base / specs["PUD_TEST"].filename)

    full_builder = ProfileBuilder()
    train_profiles = full_builder.build(train_sentences)
    pdb_test_profiles = full_builder.build(pdb_test_sentences)
    pud_profiles = full_builder.build(pud_sentences)
    feature_codebook = FeaturePrimeCodebook.from_profiles(train_profiles, channel="structural")
    pdb_ledgers = {
        key: feature_codebook.encode_profile(profile, channel="structural")
        for key, profile in pdb_test_profiles.items()
    }
    pud_ledgers = {
        key: feature_codebook.encode_profile(profile, channel="structural")
        for key, profile in pud_profiles.items()
    }

    leakage = (
        audit_target_leakage(train_profiles)
        + audit_target_leakage(pdb_test_profiles)
        + audit_target_leakage(pud_profiles)
    )
    if leakage:
        return {
            "status": Status.BLOCK,
            "reason": "TARGET_LEMMA_LEAKAGE_DETECTED",
            "source_checks": _checks_data(checks),
            "leakage": list(leakage),
            "scientific_metrics": None,
        }

    channels = ("structural", "lexical_roles", "adjacency", "morphology")
    pdb_metrics = {
        channel: evaluate_retrieval(train_profiles, pdb_test_profiles, channel=channel)
        for channel in channels
    }
    pud_metrics = {
        channel: evaluate_retrieval(train_profiles, pud_profiles, channel=channel)
        for channel in channels
    }

    erased_builder = ProfileBuilder(ProfilePolicy(relation_detail="erased"))
    no_direction_builder = ProfileBuilder(ProfilePolicy(include_direction=False))
    erased_train = erased_builder.build(train_sentences)
    erased_pud = erased_builder.build(pud_sentences)
    no_direction_train = no_direction_builder.build(train_sentences)
    no_direction_pud = no_direction_builder.build(pud_sentences)

    reversed_invariant = profile_digest(train_profiles) == profile_digest(
        full_builder.build(tuple(reversed(train_sentences)))
    )

    mapping = hash_lemma_map(train_sentences + pud_sentences)
    gauge_train = full_builder.build(rename_sentences(train_sentences, mapping))
    gauge_pud = full_builder.build(rename_sentences(pud_sentences, mapping))
    gauge_structural = evaluate_retrieval(gauge_train, gauge_pud, channel="structural")
    gauge_lexical = evaluate_retrieval(gauge_train, gauge_pud, channel="lexical_roles")

    controls = {
        "sentence_order_invariant": reversed_invariant,
        "global_lemma_gauge_structural_invariant": _aggregate_equal(
            pud_metrics["structural"], gauge_structural
        ),
        "global_lemma_gauge_lexical_invariant": _aggregate_equal(
            pud_metrics["lexical_roles"], gauge_lexical
        ),
        "direct_target_leakage_findings": [],
        "dependency_label_erasure": _summary_data(
            evaluate_retrieval(erased_train, erased_pud, channel="structural")
        ),
        "direction_erasure": _summary_data(
            evaluate_retrieval(no_direction_train, no_direction_pud, channel="structural")
        ),
    }

    anchor_diagnostics = diagnose_anchors(train_profiles, pud_profiles)
    anchors = [
        {
            "operator_id": diagnostic.operator_id,
            "prime": diagnostic.prime,
            "status": diagnostic.status,
            "train_anchor_keys": diagnostic.train_anchor_keys,
            "holdout_alias_keys": diagnostic.holdout_alias_keys,
            "missing_lemmas": diagnostic.missing_lemmas,
            "scores": [
                {
                    "key": key,
                    "score": {"numerator": numerator, "denominator": denominator},
                }
                for key, numerator, denominator in diagnostic.scores
            ],
            "note": diagnostic.note,
        }
        for diagnostic in anchor_diagnostics
    ]

    # Scientific PASS is not based on a performance threshold. It means the
    # preregistered run completed with source, leakage and invariance gates
    # intact. Numerical metrics remain observations, not accept/reject rules.
    final_source_lock = verify_acquisition_manifest(data_dir)
    if final_source_lock.status != Status.PASS:
        return {
            "status": Status.BLOCK,
            "reason": "SOURCE_BYTES_CHANGED_DURING_EXPERIMENT",
            "source_checks": _checks_data(checks),
            "source_lock_before": _source_lock_data(source_lock),
            "source_lock_after": _source_lock_data(final_source_lock),
            "scientific_metrics": None,
        }

    invariant_pass = all(
        (
            controls["sentence_order_invariant"],
            controls["global_lemma_gauge_structural_invariant"],
            controls["global_lemma_gauge_lexical_invariant"],
        )
    )

    scientific_artifacts: dict[str, Any] = {
        "status": Status.ROUTE,
        "reason": "ARTIFACT_DIRECTORY_NOT_REQUESTED",
    }
    if artifact_dir is not None:
        try:
            scientific_artifacts = export_scientific_artifacts(
                artifact_dir,
                codebook=feature_codebook,
                split_profiles={
                    "train": train_profiles,
                    "pdb_test": pdb_test_profiles,
                    "pud_holdout": pud_profiles,
                },
                anchor_diagnostics=anchors,
                source_manifest_sha256=final_source_lock.manifest_sha256,
                replace=replace_artifacts,
            )
        except Exception as exc:
            return {
                "status": Status.BLOCK,
                "reason": f"SCIENTIFIC_ARTIFACT_EXPORT_FAILED:{type(exc).__name__}:{exc}",
                "source_checks": _checks_data(checks),
                "source_lock": _source_lock_data(final_source_lock),
                "scientific_metrics": {
                    "pdb_test": {
                        channel: _summary_data(summary)
                        for channel, summary in pdb_metrics.items()
                    },
                    "pud_holdout": {
                        channel: _summary_data(summary)
                        for channel, summary in pud_metrics.items()
                    },
                },
                "scientific_artifacts": None,
            }

    return {
        "status": Status.PASS if invariant_pass else Status.BLOCK,
        "reason": (
            "PREREGISTERED_RUN_COMPLETED_WITHOUT_THRESHOLD"
            if invariant_pass
            else "INVARIANCE_GATE_FAILED"
        ),
        "source_checks": _checks_data(checks),
        "source_lock": _source_lock_data(final_source_lock),
        "corpora": {
            "train": asdict(corpus_stats(train_sentences)),
            "pdb_test": asdict(corpus_stats(pdb_test_sentences)),
            "pud_holdout": asdict(corpus_stats(pud_sentences)),
        },
        "dependency_feature_factorization": {
            "namespace": feature_codebook.namespace,
            "codebook_id": feature_codebook.codebook_id,
            "training_feature_count": len(feature_codebook.feature_to_prime),
            "pdb_test_profiles_with_unresolved_features": sum(not ledger.complete for ledger in pdb_ledgers.values()),
            "pud_holdout_profiles_with_unresolved_features": sum(not ledger.complete for ledger in pud_ledgers.values()),
            "formal_operator_namespace_separate": True,
        },
        "scientific_metrics": {
            "pdb_test": {channel: _summary_data(summary) for channel, summary in pdb_metrics.items()},
            "pud_holdout": {channel: _summary_data(summary) for channel, summary in pud_metrics.items()},
        },
        "controls": controls,
        "anchor_orientation_diagnostics": anchors,
        "scientific_artifacts": scientific_artifacts,
        "claim_boundary": [
            "retrieval evaluates transfer of dependency profiles, not philosophical truth",
            "anchor similarity may propose lexical aliases but never assigns prime semantics",
            "PASS denotes a completed auditable protocol, not semantic identity"
        ],
    }



def compare_files(
    train_path: str | Path,
    holdout_path: str | Path,
    *,
    channel: str = "structural",
) -> dict[str, Any]:
    """Run the exact retrieval protocol on any two supplied CoNLL-U files."""
    train_sentences = parse_conllu_file(train_path)
    holdout_sentences = parse_conllu_file(holdout_path)
    builder = ProfileBuilder()
    train_profiles = builder.build(train_sentences)
    holdout_profiles = builder.build(holdout_sentences)
    leakage = audit_target_leakage(train_profiles) + audit_target_leakage(holdout_profiles)
    if leakage:
        return {
            "status": Status.BLOCK,
            "reason": "TARGET_LEMMA_LEAKAGE_DETECTED",
            "findings": list(leakage),
        }
    summary = evaluate_retrieval(train_profiles, holdout_profiles, channel=channel)
    return {
        "status": summary.status,
        "train": asdict(corpus_stats(train_sentences)),
        "holdout": asdict(corpus_stats(holdout_sentences)),
        "metric": _summary_data(summary, include_records=True),
    }


def inspect_profile(
    input_path: str | Path,
    *,
    lemma: str,
    upos: str,
) -> dict[str, Any]:
    profiles = ProfileBuilder().build(parse_conllu_file(input_path))
    key = LexemeKey(lemma.casefold(), upos.upper())
    profile = profiles.get(key)
    if profile is None:
        return {
            "status": Status.BLOCK,
            "reason": "LEXEME_KEY_ABSENT",
            "key": key.canonical,
        }
    return {
        "status": Status.PASS,
        "profile": _profile_data(profile),
    }


def anchor_files(
    train_path: str | Path,
    holdout_path: str | Path,
    *,
    channel: str = "lexical_roles",
) -> dict[str, Any]:
    builder = ProfileBuilder()
    train = builder.build(parse_conllu_file(train_path))
    holdout = builder.build(parse_conllu_file(holdout_path))
    diagnostics = diagnose_anchors(train, holdout, channel=channel)
    return {
        "status": Status.ROUTE,
        "reason": "ANCHOR_SIMILARITY_IS_ORIENTATION_EVIDENCE_NOT_SEMANTIC_IDENTITY",
        "diagnostics": [
            {
                "operator_id": item.operator_id,
                "prime": item.prime,
                "status": item.status,
                "train_anchor_keys": item.train_anchor_keys,
                "holdout_alias_keys": item.holdout_alias_keys,
                "missing_lemmas": item.missing_lemmas,
                "scores": [
                    {
                        "key": key,
                        "score": {"numerator": numerator, "denominator": denominator},
                    }
                    for key, numerator, denominator in item.scores
                ],
                "note": item.note,
            }
            for item in diagnostics
        ],
    }

def _portable_default_checks(checks: tuple[SourceCheck, ...]) -> list[dict[str, Any]]:
    """Remove machine-specific build roots from the no-data release report."""
    specs = {spec.source_id: spec for spec in load_registry()}
    rows = _checks_data(checks)
    for row in rows:
        spec = specs[row["source_id"]]
        row["path"] = f"<external>/ud-2.18/{spec.filename}"
    return rows


def build_release_report(data_dir: str | Path | None = None) -> dict[str, Any]:
    if data_dir is not None:
        full = run_full_experiment(data_dir)
    else:
        source_checks = preflight()
        full = {
            "status": Status.BLOCK,
            "reason": "FULL_UD_2_18_BYTES_NOT_PRESENT_IN_BUILD_RUNTIME",
            "source_checks": _portable_default_checks(source_checks),
            "source_lock": {
                "status": Status.BLOCK,
                "reason": "ACQUISITION_MANIFEST_MISSING_WITH_EXTERNAL_BYTES",
            },
            "scientific_metrics": None,
        }
    project_legacy_report = (
        Path(__file__).resolve().parents[2]
        / "sources"
        / "user_run"
        / "full_ud_2_18_results_v0_2_blocked.json"
    )
    package_legacy_report = Path(__file__).with_name("data") / "full_ud_2_18_results_v0_2_blocked.json"
    legacy_report = project_legacy_report if project_legacy_report.exists() else package_legacy_report
    legacy_audit = audit_blocked_report(legacy_report) if legacy_report.exists() else {
        "status": Status.BLOCK,
        "reason": "V0_2_BLOCKED_REPORT_NOT_AVAILABLE_IN_INSTALLED_CONTEXT",
    }
    return {
        "schema": "rnql-dependency-induction-report/v0.2.1",
        "version": "0.2.1",
        "decision": full["status"],
        "decision_reason": full["reason"],
        "full_ud_experiment": full,
        "synthetic_witness": run_synthetic_witness(),
        "official_documentation_example": run_official_example_witness(),
        "v0_2_blocked_run_audit": legacy_audit,
        "downstream_domain_frontier": inherited_domain_frontier(),
        "semantic_alias_promotion_gate": semantic_promotion_gate(full["status"]),
        "formal_operator_semantics": "INHERITED_UNCHANGED_FROM_RNQL_V0_1",
        "prime_assignment_from_corpus": "PROHIBITED",
        "acceptance_threshold": None,
        "fitted_parameters": 0,
    }


def write_report(path: str | Path, data_dir: str | Path | None = None) -> dict[str, Any]:
    report = build_release_report(data_dir)
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report
