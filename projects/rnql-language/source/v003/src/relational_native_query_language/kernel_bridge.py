"""Compile different surface languages to one frozen-kernel QueryToken."""
from __future__ import annotations

from relational_kernel.compiler import Compiler, Decompiler
from relational_kernel.contracts import FiniteLayerContract
from relational_kernel.model import Event, History, Port

from .model import QueryIR

LAYER = "RNQL_QUERY_LAYER_v0.1"
SURFACE = Port(LAYER, "surface")
CANONICAL = Port(LAYER, "canonical_query")


def _readback(history: History) -> object:
    if not history.events:
        raise ValueError("query history must contain a parse event")
    return history.events[-1].payload["query"]


CONTRACT = FiniteLayerContract(
    contract_id="RELATIONAL_NATIVE_QUERY_LANGUAGE",
    version="0.1",
    layer=LAYER,
    legal_actions=("parse_and_normalize",),
    readback_id="canonical_query_ir",
    readback_spec={"visible": "QueryIR only", "hidden": "surface spelling and language"},
    readback=_readback,
)
COMPILER = Compiler(CONTRACT)


def query_history(surface: str, language: str, query: QueryIR) -> History:
    return History(
        initial_port=SURFACE,
        events=(
            Event(
                action="parse_and_normalize",
                source=SURFACE,
                target=CANONICAL,
                payload={"surface": surface, "language": language, "query": query},
            ),
        ),
        label=f"{language}:{surface}",
    )


def compile_surfaces(items: tuple[tuple[str, str, QueryIR], ...]) -> dict[str, object]:
    decompiler = Decompiler(COMPILER)
    compiled = tuple(decompiler.register(query_history(surface, language, query)) for surface, language, query in items)
    tokens = {item.token.token_id: item.token for item in compiled}
    first = compiled[0].token
    fiber = decompiler.decompile(first)
    return {
        "history_count": len(compiled),
        "token_count": len(tokens),
        "token_id": first.token_id,
        "imprints": tuple(item.imprint.ordered_imprint for item in compiled),
        "fiber_size": len(fiber.histories),
    }
