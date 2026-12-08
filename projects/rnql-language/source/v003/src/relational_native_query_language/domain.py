"""Small exact source-locked domain witnesses used by native-language gates."""
from __future__ import annotations

from collections import Counter
from importlib import resources
import json
from typing import Mapping

from relational_kernel.decision import Decision

from .model import QueryAnswer, QueryIR


def _load_json(name: str) -> dict[str, object]:
    return json.loads(resources.files("relational_native_query_language.data").joinpath(name).read_text(encoding="utf-8"))


def peptide_formula(query: QueryIR) -> QueryAnswer:
    witness = _load_json("gas_witness.json")
    amino = witness["amino_acids"]
    sequence = str(query.payload["sequence"]).upper()
    unknown = tuple(sorted(set(sequence) - set(amino)))
    if unknown:
        return QueryAnswer(
            Decision.ROUTE,
            query.query_id,
            {"sequence": sequence},
            {"rule": "only the exact GAS witness alphabet is source-locked in v0.1"},
            {"adapter": "PEPTIDE_GAS", "source_schema": witness["schema"]},
            tuple(f"MISSING_AMINO_ACID:{item}" for item in unknown),
        )
    totals: Counter[str] = Counter()
    histories = 1
    for residue in sequence:
        item = amino[residue]
        totals.update(item["formula"])
        histories *= int(item["synonymous_codons"])
    peptide_bonds = max(len(sequence) - 1, 0)
    totals["H"] -= 2 * peptide_bonds
    totals["O"] -= peptide_bonds
    formula = "".join(
        element + (str(totals[element]) if totals[element] != 1 else "")
        for element in ("C", "H", "N", "O", "S")
        if totals[element]
    )
    return QueryAnswer(
        Decision.PASS,
        query.query_id,
        {
            "sequence": sequence,
            "formula": formula,
            "peptide_bonds": peptide_bonds,
            "synonymous_dna_histories": histories,
        },
        {
            "identity": "sum free amino-acid formulas - (n-1) H2O",
            "codon_count_product": histories,
            "matches_source_locked_expected": sequence != "GAS" or (
                formula == witness["expected"]["formula"]
                and histories == witness["expected"]["synonymous_dna_histories"]
            ),
        },
        {"adapter": "PEPTIDE_GAS", "lineage_preserved": True, "source_schema": witness["schema"]},
    )


def hydrogen_difference(query: QueryIR) -> QueryAnswer:
    witness = _load_json("hydrogen_frequency_witness.json")
    experiment = witness["experiment"]
    source_channels = experiment["channels"]
    channels = {
        "J12": int(source_channels["nu_2S_to_6P1_2_F1"]),
        "J32": int(source_channels["nu_2S_to_6P3_2_F1"]),
    }
    requested = tuple(str(item).upper() for item in query.payload["channels"])
    missing = tuple(channel for channel in requested if channel not in channels)
    if query.payload.get("environment") != "VACUUM":
        missing += ("ENVIRONMENT:VACUUM",)
    if query.payload.get("observer") not in ("COMMON_F1_REGISTER", "COMMON_F1_REGISTER_HZ"):
        missing += ("OBSERVER:COMMON_F1_REGISTER",)
    if missing:
        return QueryAnswer(
            Decision.BLOCK,
            query.query_id,
            {"channels": requested},
            {"rule": "both source-locked channels and a common observer convention are required"},
            {"adapter": "H_QED_REGISTER_DIFFERENCE", "witness_id": witness["witness_id"]},
            tuple(f"MISSING_REQUIRED_PORT:{item}" for item in missing),
        )
    value = channels[requested[1]] - channels[requested[0]]
    return QueryAnswer(
        Decision.PASS,
        query.query_id,
        {"difference_hz": value, "orientation": f"{requested[1]}-{requested[0]}"},
        {
            "common_lower_level_cancels": True,
            "equation": "nu_b - nu_a = (E_b-E_a)/h",
            "matches_source_locked_derived_splitting": value == int(experiment["derived_splitting_hz"]),
            "source_scope": witness["claim_scope"],
        },
        {
            "adapter": "H_QED_REGISTER_DIFFERENCE",
            "source_id": experiment["source_id"],
            "witness_id": witness["witness_id"],
        },
    )


def protein_structure(query: QueryIR) -> QueryAnswer:
    missing: list[str] = []
    if query.payload.get("environment") is None:
        missing.extend(("ENVIRONMENT", "TEMPERATURE", "PH", "IONIC_STRENGTH"))
    if query.payload.get("observer") is None:
        missing.extend(("OBSERVER_METHOD", "OBSERVER_RESOLUTION"))
    if query.payload.get("given") is None:
        missing.extend(("SEQUENCE_OR_KIND", "CONFORMATIONAL_ENSEMBLE"))
    return QueryAnswer(
        Decision.ROUTE if missing else Decision.BLOCK,
        query.query_id,
        {"subject": query.payload.get("subject")},
        {
            "rule": "a protein structure is an environment- and observer-conditioned ensemble, not a single context-free value"
        },
        {"adapter": "PROTEIN_QUERY_FRONTIER"},
        tuple(f"MISSING:{item}" for item in missing) or ("NO_SOURCE_LOCKED_PROTEIN_RUNTIME_IN_v0.1",),
    )
