"""Convenience facade: surface query -> canonical parse -> runtime answer."""
from __future__ import annotations

from .model import ParseResult, QueryAnswer
from .parser_pl import parse_polish
from .queries import lower
from .runtime import NativeRuntime
from .sexpr import parse as parse_sexpr


def parse_surface(source: str, language: str = "auto") -> ParseResult:
    selected = language
    if selected == "auto":
        selected = "rnql" if source.lstrip().startswith("(") else "pl"
    if selected == "rnql":
        return lower(parse_sexpr(source))
    if selected == "pl":
        return parse_polish(source)
    raise ValueError("language must be auto, pl or rnql")


def ask(source: str, *, language: str = "auto", runtime: NativeRuntime | None = None) -> QueryAnswer | ParseResult:
    parsed = parse_surface(source, language)
    if parsed.query is None:
        return parsed
    return (runtime or NativeRuntime()).evaluate(parsed.query)
