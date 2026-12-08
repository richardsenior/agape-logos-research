"""Bridge dependency-profile derivations to the unchanged RELATIONAL_KERNEL."""
from __future__ import annotations

from typing import Iterable, Mapping

from relational_kernel.compiler import Compiler, Decompiler
from relational_kernel.contracts import FiniteLayerContract
from relational_kernel.model import Event, History, Port


LAYER = "RNQL_DEPENDENCY_PROFILE_LAYER_v0.2"
SOURCE = Port(LAYER, "dependency_derivation")
CANONICAL = Port(LAYER, "canonical_profile")


def _readback(history: History) -> object:
    if not history.events:
        raise ValueError("profile history must contain a derivation event")
    return history.events[-1].payload["profile_body"]


CONTRACT = FiniteLayerContract(
    contract_id="RNQL_DEPENDENCY_INDUCTION",
    version="0.2",
    layer=LAYER,
    legal_actions=("derive_dependency_profile",),
    readback_id="canonical_dependency_profile",
    readback_spec={
        "visible": "canonical profile body",
        "hidden": "sentence order, surface spelling and derivation route",
    },
    readback=_readback,
)
COMPILER = Compiler(CONTRACT)


def profile_history(
    profile_body: Mapping[str, object],
    *,
    route: str,
    source_digest: str,
) -> History:
    return History(
        initial_port=SOURCE,
        events=(
            Event(
                action="derive_dependency_profile",
                source=SOURCE,
                target=CANONICAL,
                payload={
                    "route": route,
                    "source_digest": source_digest,
                    "profile_body": profile_body,
                },
            ),
        ),
        label=route,
    )


def compile_derivations(
    profile_body: Mapping[str, object],
    derivations: Iterable[tuple[str, str]],
) -> dict[str, object]:
    decompiler = Decompiler(COMPILER)
    compiled = tuple(
        decompiler.register(
            profile_history(profile_body, route=route, source_digest=source_digest)
        )
        for route, source_digest in derivations
    )
    if not compiled:
        raise ValueError("at least one derivation is required")
    tokens = {item.token.token_id: item.token for item in compiled}
    first = compiled[0].token
    fiber = decompiler.decompile(first)
    return {
        "history_count": len(compiled),
        "token_count": len(tokens),
        "token_id": first.token_id,
        "imprints": [item.imprint.ordered_imprint for item in compiled],
        "fiber_size": len(fiber.histories),
    }
