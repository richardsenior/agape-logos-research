"""Tiny deterministic S-expression parser for the canonical language."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any

from relational_kernel.canonical import fingerprint

TOKEN_RE = re.compile(r'\s*(?:(?P<open>\()|(?P<close>\))|(?P<string>"(?:\\.|[^"\\])*")|(?P<atom>[^\s()]+))')


@dataclass(frozen=True, slots=True)
class SNode:
    head: str
    args: tuple[Any, ...]

    @property
    def node_id(self) -> str:
        return fingerprint(self.as_data())

    def as_data(self) -> dict[str, object]:
        return {
            "head": self.head,
            "args": tuple(_as_data(arg) for arg in self.args),
        }


def _as_data(value: Any) -> Any:
    if isinstance(value, SNode):
        return value.as_data()
    return value


def _atom(text: str) -> object:
    if text.startswith('"'):
        return json.loads(text)
    if re.fullmatch(r"-?[0-9]+", text):
        return int(text)
    return text.upper()


def parse(source: str) -> SNode:
    source = source.strip()
    tokens: list[object] = []
    position = 0
    while position < len(source):
        match = TOKEN_RE.match(source, position)
        if match is None:
            raise ValueError(f"invalid token at character {position}")
        position = match.end()
        if match.group("open"):
            tokens.append("(")
        elif match.group("close"):
            tokens.append(")")
        elif match.group("string"):
            tokens.append(_atom(match.group("string")))
        elif match.group("atom"):
            tokens.append(_atom(match.group("atom")))
    index = 0

    def read() -> object:
        nonlocal index
        if index >= len(tokens):
            raise ValueError("unexpected end of input")
        token = tokens[index]
        index += 1
        if token == "(":
            values: list[object] = []
            while True:
                if index >= len(tokens):
                    raise ValueError("unclosed list")
                if tokens[index] == ")":
                    index += 1
                    break
                values.append(read())
            if not values or not isinstance(values[0], str):
                raise ValueError("each list must start with a symbolic head")
            return SNode(values[0], tuple(values[1:]))
        if token == ")":
            raise ValueError("unexpected closing parenthesis")
        return token

    value = read()
    if index != len(tokens):
        raise ValueError("trailing tokens")
    if not isinstance(value, SNode):
        raise ValueError("top-level expression must be a list")
    return value


def render(value: object) -> str:
    if isinstance(value, SNode):
        return "(" + " ".join((value.head, *(render(arg) for arg in value.args))) + ")"
    if isinstance(value, str):
        if re.fullmatch(r"[A-Z_][A-Z0-9_.-]*", value):
            return value
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return str(value)
