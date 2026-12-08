"""Strict Polish surface adapter. Ambiguity becomes ROUTE, never a guess."""
from __future__ import annotations

import re
import unicodedata

from relational_kernel.decision import Decision

from .model import ParseResult, QueryIR

NUMBER_WORDS = {
    "jeden": 1,
    "jedynka": 1,
    "dwa": 2,
    "dwójka": 2,
    "trzy": 3,
    "trójka": 3,
    "cztery": 4,
    "sześć": 6,
    "szóstka": 6,
    "szesnaście": 16,
}


def _normalize(source: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", source).casefold().strip().rstrip("?.!").split())


def _number(text: str) -> int | None:
    return int(text) if text.isdigit() else NUMBER_WORDS.get(text)


def parse_polish(source: str) -> ParseResult:
    text = _normalize(source)

    explicit = re.fullmatch(
        r"co (?:znaczy|oznacza) (?P<n>\d+|jeden|jedynka|dwa|dwójka|trzy|trójka|cztery|sześć|szóstka|szesnaście) "
        r"jako p(?P<outer>\d+) po p(?P<inner>\d+) na (?P<carrier>węzłach|krawędziach) "
        r"w przepływie gradientowym",
        text,
    )
    if explicit:
        number = _number(explicit.group("n"))
        carrier = "C0_NODE_STATE" if explicit.group("carrier") == "węzłach" else "C1_EDGE_RELATION"
        return ParseResult(
            Decision.PASS,
            QueryIR(
                "NUMBER_MEANING",
                {
                    "number": number,
                    "namespace": "FORMAL_OPERATORS",
                    "application_order": (int(explicit.group("inner")), int(explicit.group("outer"))),
                    "runtime": "GRADIENT_FLOW",
                    "carrier": carrier,
                },
            ),
        )

    match = re.fullmatch(
        r"(?:co (?:znaczy|oznacza)|jaki jest sens liczby) "
        r"(?P<n>\d+|jeden|jedynka|dwa|dwójka|trzy|trójka|cztery|sześć|szóstka|szesnaście)"
        r"(?: jako (?P<namespace>operator|kod korpusu))?",
        text,
    )
    if match:
        number = _number(match.group("n"))
        namespace = {
            None: "ALL",
            "operator": "FORMAL_OPERATORS",
            "kod korpusu": "CORPUS_CODEBOOK",
        }[match.group("namespace")]
        return ParseResult(
            Decision.PASS,
            QueryIR(
                "NUMBER_MEANING",
                {
                    "number": number,
                    "namespace": namespace,
                    "application_order": (),
                    "runtime": "NONE",
                    "carrier": "AUTO",
                },
            ),
        )

    factor = re.fullmatch(r"rozłóż relacyjnie zdanie (?P<sentence>.+)", text)
    if factor:
        return ParseResult(
            Decision.PASS,
            QueryIR("FACTOR_TEXT", {"text": factor.group("sentence")}),
        )

    peptide = re.fullmatch(r"jaka jest formuła peptydu (?P<sequence>[a-z]+)", text)
    if peptide:
        return ParseResult(
            Decision.PASS,
            QueryIR("PEPTIDE_FORMULA", {"sequence": peptide.group("sequence").upper()}),
        )

    hydrogen = re.fullmatch(
        r"jaka jest różnica częstotliwości kanałów wodoru (?P<a>[a-z0-9_.-]+) i (?P<b>[a-z0-9_.-]+) w próżni",
        text,
    )
    if hydrogen:
        return ParseResult(
            Decision.PASS,
            QueryIR(
                "HYDROGEN_TRANSITION_DIFFERENCE",
                {
                    "channels": (hydrogen.group("a").upper(), hydrogen.group("b").upper()),
                    "environment": "VACUUM",
                    "observer": "COMMON_F1_REGISTER",
                },
            ),
        )

    protein = re.fullmatch(r"jaka jest struktura białka (?P<name>[a-z0-9_.-]+)", text)
    if protein:
        return ParseResult(
            Decision.PASS,
            QueryIR(
                "PROTEIN_STRUCTURE",
                {
                    "subject": {"head": "PROTEIN", "args": (protein.group("name").upper(),)},
                    "environment": None,
                    "observer": None,
                    "given": None,
                },
            ),
        )

    if text.startswith("co znaczy") or text.startswith("jaki jest sens"):
        return ParseResult(
            Decision.ROUTE,
            None,
            (
                "surface question is outside the frozen unambiguous templates",
                "use an explicit integer and optional namespace: operator / kod korpusu",
            ),
        )
    return ParseResult(Decision.BLOCK, None, ("no legal Polish parse",))
