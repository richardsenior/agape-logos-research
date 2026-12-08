"""Downstream grounding frontier inherited from RNQL v0.1.

Dependency profiles can suggest lexical aliases, but lexical evidence is not
allowed to promote itself into formal semantics.  This module keeps that
boundary executable by replaying three already source-locked RNQL witnesses:

* an exact hydrogen frequency relation,
* an exact peptide-composition witness,
* an intentionally unresolved protein-structure query.

The witnesses are not training targets for dependency induction.  They are
independent obligations that a future lexical alias must connect to through a
typed operator and an explicit domain adapter.
"""
from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from typing import Any

from relational_native_query_language.language import ask
from relational_native_query_language.model import ParseResult, QueryAnswer

from .model import Status


def _thaw(value: Any) -> Any:
    """Convert immutable parent-runtime values into deterministic JSON data."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(key): _thaw(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    if isinstance(value, list):
        return [_thaw(item) for item in value]
    return value


def _answer_data(answer: QueryAnswer | ParseResult) -> dict[str, Any]:
    if isinstance(answer, ParseResult):
        return {
            "decision": answer.decision.value,
            "query_id": answer.query.query_id if answer.query is not None else None,
            "value": None,
            "certificate": {},
            "imprint": {},
            "debt": list(answer.diagnostics),
        }
    return {
        "decision": answer.decision.value,
        "query_id": answer.query_id,
        "value": _thaw(answer.value),
        "certificate": _thaw(answer.certificate),
        "imprint": _thaw(answer.imprint),
        "debt": list(answer.debt),
    }


def inherited_domain_frontier() -> dict[str, Any]:
    """Replay the frozen atom→peptide→protein frontier from RNQL v0.1."""
    hydrogen = ask(
        "(ASK (TRANSITION_DIFFERENCE J12 J32) "
        "(IN VACUUM) (THROUGH COMMON_F1_REGISTER) "
        "(RETURN VALUE CERTIFICATE IMPRINT DEBT))",
        language="rnql",
    )
    peptide = ask(
        "(ASK (FORMULA (PEPTIDE GAS)) "
        "(RETURN VALUE CERTIFICATE IMPRINT DEBT))",
        language="rnql",
    )
    protein = ask(
        "(ASK (STRUCTURE (PROTEIN HEMOGLOBINA)) "
        "(RETURN VALUE CERTIFICATE IMPRINT DEBT))",
        language="rnql",
    )
    data = {
        "schema": "rnql-dependency-domain-frontier/v0.2",
        "role": "INHERITED_GROUNDING_OBLIGATIONS__NOT_DEPENDENCY_TRAINING_TARGETS",
        "hydrogen_frequency_relation": _answer_data(hydrogen),
        "peptide_composition": _answer_data(peptide),
        "protein_structure_frontier": _answer_data(protein),
        "claim_boundary": [
            "dependency similarity never changes a domain witness decision",
            "a lexical alias needs a formal type and a domain-specific operational witness",
            "a well-formed protein question may remain ROUTE when environment, observer, and ensemble are absent",
        ],
    }
    return data


def semantic_promotion_gate(dependency_experiment_status: str) -> dict[str, Any]:
    """State the exact boundary between a word profile and an RNQL alias.

    A completed dependency-transfer experiment is necessary but not sufficient.
    Alias-specific type checking, contrastive language tests and at least one
    operational witness are still required.
    """
    if dependency_experiment_status != Status.PASS:
        return {
            "status": Status.BLOCK,
            "reason": "DEPENDENCY_TRANSFER_EVIDENCE_NOT_AVAILABLE",
            "requirements": {
                "cross_corpus_dependency_transfer": dependency_experiment_status,
                "formal_operator_type_check": "NOT_REACHED",
                "contrastive_paraphrase_and_negation": "NOT_REACHED",
                "domain_operational_witness": "NOT_REACHED",
            },
            "prime_semantics_changed": False,
        }
    return {
        "status": Status.ROUTE,
        "reason": "ALIAS_SPECIFIC_FORMAL_AND_DOMAIN_WITNESSES_REQUIRED",
        "requirements": {
            "cross_corpus_dependency_transfer": Status.PASS,
            "formal_operator_type_check": "REQUIRED_PER_ALIAS",
            "contrastive_paraphrase_and_negation": "REQUIRED_PER_ALIAS",
            "domain_operational_witness": "REQUIRED_PER_ALIAS",
        },
        "prime_semantics_changed": False,
    }
