"""Human-readable Polish rendering of exact query answers."""
from __future__ import annotations

from .model import QueryAnswer


def render_answer(answer: QueryAnswer) -> str:
    lines = [f"STATUS: {answer.decision.value}"]
    value = answer.value
    if isinstance(value, dict) or hasattr(value, "get"):
        if "number" in value:
            lines.append(f"LICZBA: {value['number']}")
            factors = value.get("factorization", ())
            if factors:
                lines.append("ROZKŁAD: " + " · ".join(f"{p}^{e}" if e != 1 else str(p) for p, e in factors))
            for view in value.get("views", ()):
                namespace = view.get("namespace", "VIEW")
                if namespace == "FORMAL_OPERATORS" and "operator_id" in view:
                    lines.append(
                        f"FORMALNIE P{view['prime']}: {view['canonical_pl']} "
                        f"[{view['signature']}]"
                    )
                elif namespace == "CORPUS_CODEBOOK":
                    lines.append(
                        f"KOD KORPUSU P{view['prime']}: „{view['word']}” "
                        f"(częstość {view['frequency']}; tylko kompresja)"
                    )
                elif namespace == "FORMAL_COMPOSITION":
                    expression = view.get("expression")
                    if expression:
                        lines.append(f"PROGRAM: {expression}")
                    if "derived_operator" in view:
                        lines.append(f"OPERATOR POCHODNY: {view['derived_operator']}")
                    if "dynamic_semantics" in view:
                        lines.append(f"SEMANTYKA DYNAMICZNA: {view['dynamic_semantics']}")
                    alternatives = view.get("alternatives", ())
                    for item in alternatives:
                        lines.append(
                            f"ALTERNATYWA: {item['expression']} : "
                            f"{item['input_type']} → {item['output_type']}"
                        )
                elif view.get("meaning"):
                    lines.append(f"FORMALNIE: {view['meaning']}")
        elif "formula" in value:
            lines.append(f"PEPTYD {value['sequence']}: {value['formula']}")
            lines.append(f"WIĄZANIA PEPTYDOWE: {value['peptide_bonds']}")
            lines.append(f"WŁÓKNO HISTORII DNA: {value['synonymous_dna_histories']}")
        elif "difference_hz" in value:
            lines.append(f"RÓŻNICA: {value['difference_hz']} Hz")
        elif "ordered_prime_code" in value:
            lines.append(f"TOKENY: {' '.join(value['tokens'])}")
            lines.append(f"KOD UPORZĄDKOWANY: {value['ordered_prime_code']}")
            lines.append(f"LEDGER PIERWSZYCH: {value['prime_inventory']}")
        elif "subject" in value:
            lines.append(f"OBIEKT: {value['subject']}")
    if answer.debt:
        lines.append("BRAKI / DŁUG:")
        lines.extend(f"  - {item}" for item in answer.debt)
    return "\n".join(lines)
