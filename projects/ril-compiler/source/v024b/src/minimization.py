from __future__ import annotations

from collections import deque
from typing import Any


def _freeze(value: Any) -> Any:
    if isinstance(value, dict):
        return tuple((key, _freeze(item)) for key, item in sorted(value.items()))
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def moore_minimize(transitions: list[list[int]], outputs: list[Any]) -> dict[str, Any]:
    if not transitions:
        raise ValueError("empty machine")
    state_count = len(transitions)
    alphabet_size = len(transitions[0])
    if len(outputs) != state_count or any(len(row) != alphabet_size for row in transitions):
        raise ValueError("inconsistent machine dimensions")
    if any(target < 0 or target >= state_count for row in transitions for target in row):
        raise ValueError("transition target out of range")

    labels: dict[Any, int] = {}
    partition: list[int] = []
    for output in outputs:
        key = _freeze(output)
        if key not in labels:
            labels[key] = len(labels)
        partition.append(labels[key])

    while True:
        signatures: dict[Any, int] = {}
        updated: list[int] = []
        for state in range(state_count):
            signature = (_freeze(outputs[state]), tuple(partition[target] for target in transitions[state]))
            if signature not in signatures:
                signatures[signature] = len(signatures)
            updated.append(signatures[signature])
        if updated == partition:
            break
        partition = updated

    class_count = max(partition) + 1
    representatives = [partition.index(index) for index in range(class_count)]
    quotient_transitions = [
        [partition[transitions[representatives[index]][symbol]] for symbol in range(alphabet_size)]
        for index in range(class_count)
    ]
    quotient_outputs = [outputs[representatives[index]] for index in range(class_count)]
    class_sizes = [partition.count(index) for index in range(class_count)]

    witnesses: list[dict[str, Any]] = []
    unresolved = 0
    maximum = 0
    for left in range(class_count):
        for right in range(left + 1, class_count):
            witness = distinguishing_word(quotient_transitions, quotient_outputs, left, right)
            if witness is None:
                unresolved += 1
            else:
                maximum = max(maximum, len(witness))
                witnesses.append({"left": left, "right": right, "word": witness})

    violations = 0
    for state in range(state_count):
        for other in range(state + 1, state_count):
            if partition[state] != partition[other]:
                continue
            for symbol in range(alphabet_size):
                violations += int(partition[transitions[state][symbol]] != partition[transitions[other][symbol]])

    return {
        "state_count": state_count,
        "alphabet_size": alphabet_size,
        "minimal_class_count": class_count,
        "partition": partition,
        "class_sizes": class_sizes,
        "quotient_transitions": quotient_transitions,
        "quotient_outputs": quotient_outputs,
        "congruence_violation_count": violations,
        "unresolved_pair_count": unresolved,
        "maximum_distinguishing_word_length": maximum,
        "witnesses": witnesses,
    }


def distinguishing_word(transitions: list[list[int]], outputs: list[Any], left: int, right: int) -> list[int] | None:
    if _freeze(outputs[left]) != _freeze(outputs[right]):
        return []
    queue = deque([(left, right, [])])
    visited = {(left, right)}
    alphabet_size = len(transitions[0])
    while queue:
        a, b, word = queue.popleft()
        for symbol in range(alphabet_size):
            na, nb = transitions[a][symbol], transitions[b][symbol]
            candidate = word + [symbol]
            if _freeze(outputs[na]) != _freeze(outputs[nb]):
                return candidate
            pair = (na, nb)
            if pair not in visited:
                visited.add(pair)
                queue.append((na, nb, candidate))
    return None
