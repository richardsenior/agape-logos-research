"""Lower canonical S-expressions into language-independent QueryIR."""
from __future__ import annotations

from relational_kernel.decision import Decision

from .model import ParseResult, QueryIR
from .sexpr import SNode


def _child(node: SNode, head: str) -> SNode | None:
    return next((arg for arg in node.args if isinstance(arg, SNode) and arg.head == head), None)


def lower(node: SNode) -> ParseResult:
    if node.head != "ASK":
        return ParseResult(Decision.BLOCK, None, ("top-level head must be ASK",))
    if not node.args or not isinstance(node.args[0], SNode):
        return ParseResult(Decision.BLOCK, None, ("ASK requires a query body",))
    body = node.args[0]
    return_node = _child(node, "RETURN")
    return_fields = tuple(
        str(item) for item in return_node.args
    ) if return_node else ("VALUE", "STATUS", "CERTIFICATE", "IMPRINT", "DEBT")

    if body.head == "MEANING" and len(body.args) == 1 and isinstance(body.args[0], SNode):
        number_node = body.args[0]
        if number_node.head != "NUMBER" or len(number_node.args) != 1 or not isinstance(number_node.args[0], int):
            return ParseResult(Decision.BLOCK, None, ("MEANING requires (NUMBER <positive-int>)",))
        using = _child(node, "USING")
        namespace = str(using.args[0]) if using and using.args else "ALL"
        composition_node = _child(node, "AS")
        application_order: tuple[int, ...] = ()
        if composition_node and composition_node.args and isinstance(composition_node.args[0], SNode):
            comp = composition_node.args[0]
            if comp.head != "COMPOSE":
                return ParseResult(Decision.BLOCK, None, ("AS requires COMPOSE",))
            outer_to_inner: list[int] = []
            for item in comp.args:
                if not isinstance(item, str) or not item.startswith("P") or not item[1:].isdigit():
                    return ParseResult(Decision.BLOCK, None, ("COMPOSE accepts P<prime> symbols",))
                outer_to_inner.append(int(item[1:]))
            application_order = tuple(reversed(outer_to_inner))
        under = _child(node, "UNDER")
        runtime = str(under.args[0]) if under and under.args else "NONE"
        on = _child(node, "ON")
        carrier = str(on.args[0]) if on and on.args else "AUTO"
        query = QueryIR(
            kind="NUMBER_MEANING",
            payload={
                "number": number_node.args[0],
                "namespace": namespace,
                "application_order": application_order,
                "runtime": runtime,
                "carrier": carrier,
            },
            return_fields=return_fields,
        )
        return ParseResult(Decision.PASS, query)

    if body.head == "FACTOR_TEXT" and len(body.args) == 1 and isinstance(body.args[0], str):
        return ParseResult(
            Decision.PASS,
            QueryIR("FACTOR_TEXT", {"text": body.args[0]}, return_fields),
        )

    if body.head == "FORMULA" and len(body.args) == 1 and isinstance(body.args[0], SNode):
        subject = body.args[0]
        if subject.head == "PEPTIDE" and len(subject.args) == 1 and isinstance(subject.args[0], str):
            return ParseResult(
                Decision.PASS,
                QueryIR("PEPTIDE_FORMULA", {"sequence": subject.args[0]}, return_fields),
            )

    if body.head == "TRANSITION_DIFFERENCE":
        if len(body.args) != 2 or not all(isinstance(arg, str) for arg in body.args):
            return ParseResult(Decision.BLOCK, None, ("TRANSITION_DIFFERENCE requires two channel IDs",))
        env = _child(node, "IN")
        observer = _child(node, "THROUGH")
        return ParseResult(
            Decision.PASS,
            QueryIR(
                "HYDROGEN_TRANSITION_DIFFERENCE",
                {
                    "channels": tuple(body.args),
                    "environment": env.args[0] if env and env.args else "UNSPECIFIED",
                    "observer": observer.args[0] if observer and observer.args else "UNSPECIFIED",
                },
                return_fields,
            ),
        )

    if body.head == "STRUCTURE" and len(body.args) == 1 and isinstance(body.args[0], SNode):
        subject = body.args[0]
        if subject.head == "PROTEIN":
            env = _child(node, "IN")
            observer = _child(node, "THROUGH")
            given = _child(node, "GIVEN")
            return ParseResult(
                Decision.PASS,
                QueryIR(
                    "PROTEIN_STRUCTURE",
                    {
                        "subject": subject.as_data(),
                        "environment": env.as_data() if env else None,
                        "observer": observer.as_data() if observer else None,
                        "given": given.as_data() if given else None,
                    },
                    return_fields,
                ),
            )

    return ParseResult(Decision.BLOCK, None, (f"unsupported query body: {body.head}",))
