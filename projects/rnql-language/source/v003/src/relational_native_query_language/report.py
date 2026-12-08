"""Deterministic scientific report for all v0.1 witnesses."""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from relational_kernel.canonical import canonical_data, fingerprint

from .corpus import RelationalCorpus, load_manifest, load_records
from .induction import candidate_report, rank_of_word
from .kernel_bridge import compile_surfaces
from .operators import BY_PRIME, registry_as_data
from .parser_pl import parse_polish
from .queries import lower
from .runtime import NativeRuntime
from .sexpr import parse as parse_sexpr, render


def _answer_data(answer: object) -> object:
    return canonical_data(answer)


def build_report() -> dict[str, object]:
    records = load_records()
    corpus = RelationalCorpus(records)
    runtime = NativeRuntime(corpus)

    canonical_two = '(ASK (MEANING (NUMBER 2)) (USING FORMAL_OPERATORS) (RETURN VALUE STATUS CERTIFICATE IMPRINT DEBT))'
    parsed_canonical_two = lower(parse_sexpr(canonical_two))
    parsed_polish_two = parse_polish("Co znaczy 2 jako operator?")
    assert parsed_canonical_two.query is not None and parsed_polish_two.query is not None

    canonical_six = '(ASK (MEANING (NUMBER 6)) (USING FORMAL_OPERATORS) (AS (COMPOSE P3 P2)) (ON C0_NODE_STATE) (UNDER GRADIENT_FLOW) (RETURN VALUE STATUS CERTIFICATE IMPRINT DEBT))'
    parsed_six = lower(parse_sexpr(canonical_six))
    assert parsed_six.query is not None

    query_16 = parse_polish("Co znaczy 16?")
    gas = parse_polish("Jaka jest formuła peptydu GAS?")
    protein = parse_polish("Jaka jest struktura białka hemoglobina?")
    hydrogen = parse_polish("Jaka jest różnica częstotliwości kanałów wodoru J12 i J32 w próżni?")
    text_a = parse_polish("Rozłóż relacyjnie zdanie to i to")
    text_b = parse_polish("Rozłóż relacyjnie zdanie i to to")
    assert query_16.query and gas.query and protein.query and hydrogen.query and text_a.query and text_b.query

    surfaces = compile_surfaces((
        ("Co znaczy 2 jako operator?", "pl", parsed_polish_two.query),
        (canonical_two, "rnql", parsed_canonical_two.query),
    ))

    target_words = ("gradient", "różnica", "pomiędzy", "stabilność", "stabilizacja", "równowaga")
    profiles = {}
    for word in target_words:
        profile = corpus.profile(word)
        profiles[word] = {
            "profile": canonical_data(profile) if profile else None,
            "directional_rank": rank_of_word(corpus, "DIRECTIONAL_DIFFERENCE", word),
            "mediation_rank": rank_of_word(corpus, "BETWEEN_RETURN", word),
            "persistence_rank": rank_of_word(corpus, "PERSISTENT_IMPRINT", word),
            "evidence": corpus.evidence(word, 3),
        }

    report = {
        "schema": "relational-native-query-language-report/v0.1",
        "verdict": "STRUCTURAL_PASS__LEXICAL_SEMANTICS_ROUTE",
        "core_findings": {
            "number_is_not_a_sentence": True,
            "prime_factorization_is_commutative_inventory": True,
            "ordered_typed_ast_is_required": True,
            "corpus_frequency_code_is_not_ontology": True,
            "latent_corpus_axes_have_permutation_gauge": True,
        },
        "corpus": {
            "manifest": load_manifest(),
            "observed_token_count": corpus.token_count,
            "observed_vocabulary": len(corpus.vocabulary),
            "frequency_codebook_id": corpus.codebook.codebook_id,
            "first_frequency_codes": tuple(
                {"prime": prime, "word": corpus.codebook.word_for_prime(prime), "count": corpus.codebook.counts[corpus.codebook.word_for_prime(prime)]}
                for prime in sorted((int(key) for key in corpus.codebook.prime_to_word))[:12]
            ),
        },
        "formal_operator_registry": registry_as_data(),
        "induction": {
            "directional_mode": candidate_report(corpus, "DIRECTIONAL_DIFFERENCE", 12),
            "mediation_mode": candidate_report(corpus, "BETWEEN_RETURN", 12),
            "persistent_mode": candidate_report(corpus, "PERSISTENT_IMPRINT", 12),
            "target_word_audit": profiles,
        },
        "queries": {
            "two_formal": _answer_data(runtime.evaluate(parsed_polish_two.query)),
            "two_all_namespaces": _answer_data(runtime.evaluate(parse_polish("Co znaczy 2?").query)),
            "six_bare": _answer_data(runtime.evaluate(parse_polish("Co znaczy 6 jako operator?").query)),
            "six_typed_stability": _answer_data(runtime.evaluate(parsed_six.query)),
            "six_polish_typed": _answer_data(runtime.evaluate(parse_polish("Co znaczy 6 jako P3 po P2 na węzłach w przepływie gradientowym?").query)),
            "sixteen": _answer_data(runtime.evaluate(query_16.query)),
            "hydrogen": _answer_data(runtime.evaluate(hydrogen.query)),
            "gas": _answer_data(runtime.evaluate(gas.query)),
            "protein": _answer_data(runtime.evaluate(protein.query)),
            "text_factor_a": _answer_data(runtime.evaluate(text_a.query)),
            "text_factor_b": _answer_data(runtime.evaluate(text_b.query)),
        },
        "surface_invariance": surfaces,
        "roundtrip": {
            "canonical_input": canonical_six,
            "canonical_render": render(parse_sexpr(canonical_six)),
            "stable": render(parse_sexpr(render(parse_sexpr(canonical_six)))) == render(parse_sexpr(canonical_six)),
        },
        "claim_boundaries": (
            "P2 and P3 are typed modeling definitions fixed by the operator registry, not discovered natural meanings of arithmetic primes.",
            "The 10k corpus induces exact relation profiles and compression codes, but does not identify a unique semantic orientation without a typed external operator.",
            "P3 after P2 equals a graph Laplacian in the exact witness; stabilization follows only after selecting gradient-flow runtime.",
            "The protein query gate checks answerability; it does not predict a protein conformation.",
        ),
    }
    report["report_id"] = fingerprint(report)
    return report


def write_report(path: Path) -> dict[str, object]:
    report = build_report()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report
