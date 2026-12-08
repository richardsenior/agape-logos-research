"""Induce a complete action vocabulary and its non-commutative closure."""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from itertools import product

from relational_kernel.decision import Decision

from .model import (
    DerivedGenerator,
    GestureAction,
    IdentityDiscovery,
    MotorVocabulary,
    NoncommutativeAlgebra,
    Permutation,
    SegmentationResult,
    StateQuotient,
)
from .motor import reverse_signature, signature_id
from .quotient import episode_clusters


def identity_permutation(size: int) -> Permutation:
    return tuple(range(size))


def inverse_permutation(value: Permutation) -> Permutation:
    output = [-1] * len(value)
    for source, target in enumerate(value):
        if not 0 <= target < len(value) or output[target] != -1:
            raise ValueError("value is not a permutation")
        output[target] = source
    return tuple(output)


def apply_word(state: int, word: tuple[Permutation, ...]) -> int:
    current = state
    for action in word:
        current = action[current]
    return current


def word_permutation(word: tuple[Permutation, ...], size: int) -> Permutation:
    return tuple(apply_word(state, word) for state in range(size))


def compose(left: Permutation, right: Permutation) -> Permutation:
    """Chronological composition: apply left, then right."""
    if len(left) != len(right):
        raise ValueError("permutations must share one carrier")
    return tuple(right[left[state]] for state in range(len(left)))


def power_permutation(value: Permutation, exponent: int) -> Permutation:
    if exponent < 0:
        return power_permutation(inverse_permutation(value), -exponent)
    output = identity_permutation(len(value))
    for _ in range(exponent):
        output = compose(output, value)
    return output


def permutation_order(value: Permutation) -> int:
    current = identity_permutation(len(value))
    for candidate in range(1, len(value) + 1):
        current = compose(current, value)
        if current == identity_permutation(len(value)):
            return candidate
    raise RuntimeError("permutation order not found")


def commutator(left: Permutation, right: Permutation) -> Permutation:
    return word_permutation(
        (
            inverse_permutation(left),
            inverse_permutation(right),
            left,
            right,
        ),
        len(left),
    )


def permutation_fingerprint(value: Permutation) -> str:
    body = json.dumps(value, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(body).hexdigest()


def build_motor_vocabulary(
    segmentation: SegmentationResult,
    identity: IdentityDiscovery,
    quotient: StateQuotient,
) -> MotorVocabulary:
    if (
        segmentation.status is not Decision.PASS
        or identity.status is not Decision.PASS
        or quotient.status is not Decision.PASS
        or identity.identity_signature is None
    ):
        return MotorVocabulary(
            status=Decision.ROUTE,
            rest_point=segmentation.rest_point,
            identity_action_id=None,
            actions=(),
            reasons=("SEGMENTATION_IDENTITY_AND_STATE_QUOTIENT_ARE_REQUIRED",),
        )
    clusters = {episode_id: (before, after) for episode_id, before, after in episode_clusters(segmentation, quotient)}
    maps: dict[tuple[tuple[int, int], ...], dict[int, int]] = defaultdict(dict)
    counts: dict[tuple[tuple[int, int], ...], int] = defaultdict(int)
    for episode in segmentation.episodes:
        before, after = clusters[episode.episode_id]
        previous = maps[episode.signature].get(before)
        if previous is not None and previous != after:
            return MotorVocabulary(
                status=Decision.BLOCK,
                rest_point=segmentation.rest_point,
                identity_action_id=None,
                actions=(),
                reasons=("ONE_MOTOR_TRACE_CLASS_HAS_CONTEXT_DEPENDENT_WORLD_ENDPOINTS",),
            )
        maps[episode.signature][before] = after
        counts[episode.signature] += 1
    action_id_by_signature = {signature: signature_id(signature) for signature in maps}
    preliminary: list[GestureAction] = []
    for signature in sorted(maps):
        mapping = maps[signature]
        if set(mapping) != set(range(quotient.cluster_count)):
            return MotorVocabulary(
                status=Decision.ROUTE,
                rest_point=segmentation.rest_point,
                identity_action_id=None,
                actions=(),
                reasons=("A_LEARNED_MOTOR_TRACE_CLASS_DOES_NOT_COVER_THE_FULL_STATE_QUOTIENT",),
            )
        permutation = tuple(mapping[index] for index in range(quotient.cluster_count))
        if len(set(permutation)) != quotient.cluster_count:
            return MotorVocabulary(
                status=Decision.BLOCK,
                rest_point=segmentation.rest_point,
                identity_action_id=None,
                actions=(),
                reasons=("A_LEARNED_MOTOR_TRACE_CLASS_IS_NOT_INVERTIBLE",),
            )
        inverse_signature = reverse_signature(signature)
        inverse_id = action_id_by_signature.get(inverse_signature)
        role = "IDENTITY" if signature == identity.identity_signature else "UNORIENTED_PRIMITIVE_CANDIDATE"
        preliminary.append(
            GestureAction(
                action_id=action_id_by_signature[signature],
                signature=signature,
                role=role,
                inverse_action_id=inverse_id,
                permutation=permutation,
                witnessed_edges=counts[signature],
            )
        )
    identity_actions = [item for item in preliminary if item.role == "IDENTITY"]
    if len(identity_actions) != 1:
        return MotorVocabulary(
            status=Decision.ROUTE,
            rest_point=segmentation.rest_point,
            identity_action_id=None,
            actions=tuple(preliminary),
            reasons=("EXACTLY_ONE_IDENTITY_GESTURE_CLASS_IS_REQUIRED",),
        )
    unit = identity_permutation(quotient.cluster_count)
    if identity_actions[0].permutation != unit:
        return MotorVocabulary(
            status=Decision.BLOCK,
            rest_point=segmentation.rest_point,
            identity_action_id=identity_actions[0].action_id,
            actions=tuple(preliminary),
            reasons=("LOW_MOTION_GESTURE_DOES_NOT_INDUCE_THE_IDENTITY_PERMUTATION",),
        )
    action_by_id = {item.action_id: item for item in preliminary}
    for item in preliminary:
        if item.role == "IDENTITY":
            continue
        if item.inverse_action_id is None or item.inverse_action_id not in action_by_id:
            return MotorVocabulary(
                status=Decision.ROUTE,
                rest_point=segmentation.rest_point,
                identity_action_id=identity_actions[0].action_id,
                actions=tuple(preliminary),
                reasons=("A_NONIDENTITY_MOTOR_TRACE_HAS_NO_REVERSED_TRACE_CLASS",),
            )
        inverse_action = action_by_id[item.inverse_action_id]
        if compose(item.permutation, inverse_action.permutation) != unit or compose(inverse_action.permutation, item.permutation) != unit:
            return MotorVocabulary(
                status=Decision.BLOCK,
                rest_point=segmentation.rest_point,
                identity_action_id=identity_actions[0].action_id,
                actions=tuple(preliminary),
                reasons=("TRACE_REVERSAL_DOES_NOT_MATCH_WORLD_ACTION_INVERSION",),
            )
    return MotorVocabulary(
        status=Decision.PASS,
        rest_point=segmentation.rest_point,
        identity_action_id=identity_actions[0].action_id,
        actions=tuple(preliminary),
        reasons=(
            "ACTION_CLASSES_ARE_INDUCED_FROM_TIME_WARP_INVARIANT_MOTOR_PATHS_WITHOUT_INPUT_ACTION_IDS",
            "TRACE_REVERSAL_AND_WORLD_EFFECT_IDENTIFY_TWO_INVERSE_PRIMITIVE_FAMILIES",
        ),
    )


def _inverse_pairs(vocabulary: MotorVocabulary) -> tuple[tuple[str, str], ...]:
    pairs: set[tuple[str, str]] = set()
    for action in vocabulary.actions:
        if action.role == "IDENTITY" or action.inverse_action_id is None:
            continue
        pairs.add(tuple(sorted((action.action_id, action.inverse_action_id))))
    return tuple(sorted(pairs))


def _normal_form(
    first: Permutation,
    second: Permutation,
    third: Permutation,
    fourth: Permutation,
) -> tuple[tuple[tuple[int, int, int, int], int], ...]:
    state_count = len(first)
    anchor = 0
    output: list[tuple[tuple[int, int, int, int], int]] = []
    for exponents in product(range(5), repeat=4):
        current = anchor
        for generator, exponent in zip((first, second, third, fourth), exponents, strict=True):
            current = apply_word(current, tuple(generator for _ in range(exponent)))
        output.append((exponents, current))
    return tuple(output)


def infer_noncommutative_algebra(vocabulary: MotorVocabulary, quotient: StateQuotient) -> NoncommutativeAlgebra:
    if vocabulary.status is not Decision.PASS or quotient.status is not Decision.PASS or vocabulary.identity_action_id is None:
        return NoncommutativeAlgebra(
            status=Decision.ROUTE,
            identity_action_id=vocabulary.identity_action_id,
            primitive_action_ids=(),
            inverse_action_ids=(),
            derived_generators=(),
            normal_form_coordinates=(),
            normal_form_count=0,
            state_count=quotient.cluster_count,
            candidate_basis_count=0,
            ab_ba_different_states=0,
            reasons=("A_COMPLETE_MOTOR_VOCABULARY_AND_STATE_QUOTIENT_ARE_REQUIRED",),
        )
    pairs = _inverse_pairs(vocabulary)
    if len(pairs) != 2:
        return NoncommutativeAlgebra(
            status=Decision.ROUTE,
            identity_action_id=vocabulary.identity_action_id,
            primitive_action_ids=(),
            inverse_action_ids=(),
            derived_generators=(),
            normal_form_coordinates=(),
            normal_form_count=0,
            state_count=quotient.cluster_count,
            candidate_basis_count=0,
            ab_ba_different_states=0,
            reasons=("EXACTLY_TWO_NONIDENTITY_INVERSE_PAIRS_ARE_REQUIRED_BY_THIS_GATE",),
        )
    action_by_id = {item.action_id: item for item in vocabulary.actions}
    unit = identity_permutation(quotient.cluster_count)
    candidates: list[tuple[tuple[str, ...], str, str, str, str, Permutation, Permutation, Permutation, Permutation]] = []
    for first_pair_index, second_pair_index in ((0, 1), (1, 0)):
        for first_id in pairs[first_pair_index]:
            for second_id in pairs[second_pair_index]:
                first = action_by_id[first_id].permutation
                second = action_by_id[second_id].permutation
                derived_c = commutator(first, second)
                derived_d = commutator(first, derived_c)
                if derived_c == unit or derived_d == unit:
                    continue
                if commutator(second, derived_c) != unit:
                    continue
                if commutator(first, derived_d) != unit or commutator(second, derived_d) != unit:
                    continue
                if any(permutation_order(item) != 5 for item in (first, second, derived_c, derived_d)):
                    continue
                normal = _normal_form(first, second, derived_c, derived_d)
                if len({state for _, state in normal}) != quotient.cluster_count:
                    continue
                first_inverse = action_by_id[first_id].inverse_action_id
                second_inverse = action_by_id[second_id].inverse_action_id
                assert first_inverse is not None and second_inverse is not None
                key = (
                    permutation_fingerprint(first),
                    permutation_fingerprint(second),
                    permutation_fingerprint(derived_c),
                    permutation_fingerprint(derived_d),
                )
                candidates.append((key, first_id, second_id, first_inverse, second_inverse, first, second, derived_c, derived_d))
    if not candidates:
        return NoncommutativeAlgebra(
            status=Decision.ROUTE,
            identity_action_id=vocabulary.identity_action_id,
            primitive_action_ids=(),
            inverse_action_ids=(),
            derived_generators=(),
            normal_form_coordinates=(),
            normal_form_count=0,
            state_count=quotient.cluster_count,
            candidate_basis_count=0,
            ab_ba_different_states=0,
            reasons=("NO_CLASS_THREE_NILPOTENT_ACTION_BASIS_WAS_IDENTIFIED",),
        )
    candidates.sort(key=lambda item: item[0])
    _, first_id, second_id, first_inv_id, second_inv_id, first, second, derived_c, derived_d = candidates[0]
    normal = _normal_form(first, second, derived_c, derived_d)
    state_to_coord = {state: coordinate for coordinate, state in normal}
    ab = compose(first, second)
    ba = compose(second, first)
    different = sum(left != right for left, right in zip(ab, ba, strict=True))
    return NoncommutativeAlgebra(
        status=Decision.PASS,
        identity_action_id=vocabulary.identity_action_id,
        primitive_action_ids=(first_id, second_id),
        inverse_action_ids=(first_inv_id, second_inv_id),
        derived_generators=(
            DerivedGenerator(
                generator_id="P5_COMMUTATOR",
                prime_address=5,
                depth=2,
                formula="[P2,P3]=P2^-1 P3^-1 P2 P3",
                permutation=derived_c,
                order=permutation_order(derived_c),
                nontrivial=derived_c != unit,
            ),
            DerivedGenerator(
                generator_id="P7_NESTED_COMMUTATOR",
                prime_address=7,
                depth=3,
                formula="[P2,P5]=P2^-1 P5^-1 P2 P5",
                permutation=derived_d,
                order=permutation_order(derived_d),
                nontrivial=derived_d != unit,
            ),
        ),
        normal_form_coordinates=tuple(sorted((state, coordinate) for state, coordinate in state_to_coord.items())),
        normal_form_count=len(state_to_coord),
        state_count=quotient.cluster_count,
        candidate_basis_count=len(candidates),
        ab_ba_different_states=different,
        reasons=(
            "TWO_MOTOR_PRIMITIVES_GENERATE_TWO_ADDITIONAL_NONCOMMUTATIVE_DIRECTIONS",
            "THE_LOWER_CENTRAL_SERIES_CLOSES_AFTER_THE_NESTED_COMMUTATOR",
            "PRIME_VALUES_ARE_CANONICAL_ADDRESSES_BY_DISCOVERY_DEPTH_NOT_CAUSES_OF_THE_GENERATORS",
        ),
    )


__all__ = [
    "apply_word",
    "build_motor_vocabulary",
    "commutator",
    "compose",
    "identity_permutation",
    "infer_noncommutative_algebra",
    "inverse_permutation",
    "permutation_fingerprint",
    "permutation_order",
    "power_permutation",
    "word_permutation",
]
