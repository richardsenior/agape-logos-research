"""Native query runtime with explicit namespaces and typed number meanings."""
from __future__ import annotations

from importlib import resources
from itertools import permutations
from typing import Any

from relational_kernel.decision import Decision

from .corpus import RelationalCorpus, load_records
from .domain import hydrogen_difference, peptide_formula, protein_structure
from .exact_graph import edge_laplacian, node_laplacian, stabilization_certificate
from .induction import candidate_report, rank_of_word
from .model import QueryAnswer, QueryIR
from .operators import BY_PRIME, registry_as_data, type_composition, valid_compositions_for_number
from .prime_math import expanded_factors, factorize
from .text_relations import factor_text


class NativeRuntime:
    def __init__(self, corpus: RelationalCorpus | None = None) -> None:
        self.corpus = corpus or RelationalCorpus(load_records())

    def evaluate(self, query: QueryIR) -> QueryAnswer:
        if query.kind == "NUMBER_MEANING":
            return self._number_meaning(query)
        if query.kind == "PEPTIDE_FORMULA":
            return peptide_formula(query)
        if query.kind == "HYDROGEN_TRANSITION_DIFFERENCE":
            return hydrogen_difference(query)
        if query.kind == "PROTEIN_STRUCTURE":
            return protein_structure(query)
        if query.kind == "FACTOR_TEXT":
            factored = factor_text(str(query.payload["text"]), self.corpus.codebook)
            decision = Decision(factored.pop("decision"))
            debt = tuple(f"UNKNOWN_WORD:{word}" for word in factored.get("unknown_words", ()))
            return QueryAnswer(
                decision,
                query.query_id,
                factored,
                {"rule": "frequency codebook + ordered syntax + directed adjacency"},
                {"runtime": "RNQL_TEXT_RELATIONS_v0.1"},
                debt,
            )
        return QueryAnswer(
            Decision.BLOCK,
            query.query_id,
            {"kind": query.kind},
            {"rule": "unknown query kind"},
            {"runtime": "RNQL_v0.1"},
            ("UNSUPPORTED_QUERY_KIND",),
        )

    def _formal_primitive(self, number: int) -> dict[str, Any] | None:
        spec = BY_PRIME.get(number)
        if spec is None:
            return None
        aliases = candidate_report(self.corpus, spec.structural_role, 8)
        return {
            "namespace": "FORMAL_OPERATORS",
            "decision": "PASS",
            "prime": number,
            "operator_id": spec.operator_id,
            "signature": spec.signature,
            "structural_role": spec.structural_role,
            "canonical_pl": spec.canonical_pl,
            "assignment_rule": "canonical ordering of frozen typed primitive signatures",
            "corpus_alignment": aliases,
        }

    def _corpus_code(self, number: int) -> dict[str, Any] | None:
        word = self.corpus.codebook.word_for_prime(number)
        if word is None:
            return None
        profile = self.corpus.profile(word)
        return {
            "namespace": "CORPUS_CODEBOOK",
            "decision": "PASS",
            "prime": number,
            "word": word,
            "frequency": self.corpus.codebook.counts[word],
            "codebook_id": self.corpus.codebook.codebook_id,
            "semantic_status": "COMPRESSION_ONLY",
            "profile": {
                "document_frequency": profile.document_frequency if profile else 0,
                "directionality": [profile.directionality.numerator, profile.directionality.denominator] if profile else [0, 1],
                "bridge_density": [profile.bridge_density.numerator, profile.bridge_density.denominator] if profile else [0, 1],
            },
        }

    def _composition_value(self, application_order: tuple[int, ...], runtime: str, carrier: str) -> tuple[Decision, dict[str, Any], tuple[str, ...]]:
        try:
            composition = type_composition(application_order, None if carrier == "AUTO" else carrier)
        except (KeyError, TypeError, ValueError) as exc:
            return Decision.BLOCK, {"application_order": application_order}, (str(exc),)
        value: dict[str, Any] = {
            "application_order": application_order,
            "expression": composition.expression,
            "input_type": composition.input_type,
            "output_type": composition.output_type,
            "prime_inventory": dict(composition.inventory),
        }
        if application_order == (2, 3):
            value["derived_operator"] = "NODE_LAPLACIAN_L0"
            value["matrix"] = node_laplacian()
            if runtime == "GRADIENT_FLOW":
                value["dynamic_semantics"] = "STABILIZATION"
                value["certificate"] = stabilization_certificate()
                return Decision.PASS, value, ()
        elif application_order == (3, 2):
            value["derived_operator"] = "EDGE_LAPLACIAN_L1"
            value["matrix"] = edge_laplacian()
            if runtime == "GRADIENT_FLOW":
                value["dynamic_semantics"] = "EDGE_RELATION_RELAXATION"
                return Decision.PASS, value, ()
        if runtime != "NONE":
            return Decision.ROUTE, value, ("NO_RUNTIME_SEMANTICS_CERTIFIED_FOR_THIS_COMPOSITION",)
        return Decision.PASS, value, ()

    def _number_meaning(self, query: QueryIR) -> QueryAnswer:
        number = int(query.payload["number"])
        if number < 1:
            return QueryAnswer(Decision.BLOCK, query.query_id, {"number": number}, {"rule": "positive integers only"}, {"runtime": "RNQL_v0.1"}, ("NON_POSITIVE_INTEGER",))
        namespace = str(query.payload.get("namespace", "ALL"))
        application_order = tuple(int(item) for item in query.payload.get("application_order", ()))
        runtime = str(query.payload.get("runtime", "NONE"))
        carrier = str(query.payload.get("carrier", "AUTO"))
        views: list[dict[str, Any]] = []
        debt: list[str] = []
        decisions: list[Decision] = []

        if number == 1 and namespace in ("ALL", "FORMAL_OPERATORS"):
            views.append({
                "namespace": "FORMAL_OPERATORS",
                "decision": "PASS",
                "number": 1,
                "meaning": "UNIT_ENVIRONMENT_ROOT",
                "claim_boundary": "modeling unit; 1 is not a prime",
            })
            decisions.append(Decision.PASS)

        if namespace in ("ALL", "FORMAL_OPERATORS"):
            primitive = self._formal_primitive(number)
            if primitive:
                views.append(primitive)
                decisions.append(Decision.PASS)
            if application_order:
                product = 1
                for prime in application_order:
                    product *= prime
                if product != number:
                    decisions.append(Decision.BLOCK)
                    debt.append("COMPOSITION_PRIME_INVENTORY_DOES_NOT_MULTIPLY_TO_NUMBER")
                else:
                    decision, value, local_debt = self._composition_value(application_order, runtime, carrier)
                    views.append({"namespace": "FORMAL_COMPOSITION", "decision": decision.value, **value})
                    decisions.append(decision)
                    debt.extend(local_debt)
            elif number > 1 and primitive is None:
                alternatives = valid_compositions_for_number(number)
                if alternatives:
                    views.append({
                        "namespace": "FORMAL_COMPOSITION",
                        "decision": "ROUTE" if len(alternatives) != 1 else "PASS",
                        "factorization": factorize(number),
                        "alternatives": tuple({
                            "application_order": alt.application_order,
                            "expression": alt.expression,
                            "input_type": alt.input_type,
                            "output_type": alt.output_type,
                        } for alt in alternatives),
                    })
                    decision = Decision.PASS if len(alternatives) == 1 else Decision.ROUTE
                    decisions.append(decision)
                    if decision is Decision.ROUTE:
                        debt.append("ORDERED_COMPOSITION_OR_CARRIER_REQUIRED")
                else:
                    factors = expanded_factors(number)
                    if factors:
                        views.append({
                            "namespace": "FORMAL_COMPOSITION",
                            "decision": "ROUTE",
                            "factorization": factorize(number),
                            "reason": "factorization is an inventory, not an ordered and typed program",
                            "possible_power_roles": ("MULTIPLICITY", "REFINEMENT_DEPTH", "HARMONIC_ORDER", "ITERATION"),
                        })
                        decisions.append(Decision.ROUTE)
                        debt.append("POWER_OR_COMPOSITION_SEMANTICS_REQUIRED")

        if namespace in ("ALL", "CORPUS_CODEBOOK"):
            code = self._corpus_code(number)
            if code:
                views.append(code)
                decisions.append(Decision.PASS)
            else:
                decisions.append(Decision.ROUTE)
                debt.append("NUMBER_NOT_ASSIGNED_IN_CORPUS_PRIME_CODEBOOK")

        if not views:
            return QueryAnswer(Decision.BLOCK, query.query_id, {"number": number}, {"rule": "no legal namespace view"}, {"runtime": "RNQL_v0.1"}, tuple(debt or ("NO_VIEW",)))
        if Decision.BLOCK in decisions:
            overall = Decision.BLOCK
        elif Decision.ROUTE in decisions or (namespace == "ALL" and len(views) > 1):
            overall = Decision.ROUTE
            if namespace == "ALL" and len(views) > 1:
                debt.append("NAMESPACE_REQUIRED_FOR_ONE_UNAMBIGUOUS_MEANING")
        else:
            overall = Decision.PASS
        return QueryAnswer(
            overall,
            query.query_id,
            {
                "number": number,
                "factorization": factorize(number),
                "views": tuple(views),
            },
            {
                "formal_registry": registry_as_data(),
                "corpus_tokens": self.corpus.token_count,
                "corpus_vocabulary": len(self.corpus.vocabulary),
                "no_direct_numeral_label_leakage": True,
            },
            {
                "runtime": "RELATIONAL_NATIVE_QUERY_LANGUAGE_v0.1",
                "codebook_id": self.corpus.codebook.codebook_id,
            },
            tuple(dict.fromkeys(debt)),
        )
