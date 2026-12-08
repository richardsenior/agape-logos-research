#!/usr/bin/env python3
"""RelationalStereoCordon v0.4.4-dev.

A small, target-free synthetic gate for discovering a self-decoding closed
cordon from one scalar function.  The construction uses two *observational
faces* made from phase-shifted copies of the same signal.  It does not claim
that the two faces are independent physical fields.

Pipeline
--------

scalar oracle x(t)
    -> transverse zero ports
    -> same-orientation zero-to-zero loop windows
    -> self-selected relative phase separation
    -> common/differential stereo faces H,V
    -> closed planar trajectory
    -> normalized curvature K(u)=L*kappa(Lu)
    -> minimum dyadic readback layer m*
    -> quaternary execution strand + exact phase residuals
    -> reverse-complement readback and closure ledger

The quaternary strand is not a semantic token.  A SHA-256 digest is used only
as an integrity address for a complete cordon certificate.

Python standard library only.  No ECG, labels, clinical target, DNA biology,
quantum or RH claim is used by the executable model.
"""
from __future__ import annotations

import bisect
import hashlib
import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import median
from typing import Any, Callable, Iterable, Sequence, TypeAlias

SCHEMA = "rnql-relational-stereo-cordon/v0.4.4-dev"
MODEL_NAME = "ZERO_RELATIVE_STEREO_CURVATURE_CORDON"
TAU = 2.0 * math.pi
Point2: TypeAlias = tuple[float, float]
ScalarOracle: TypeAlias = Callable[[float], float]


# ---------------------------------------------------------------------------
# Deterministic serialization and numerical helpers
# ---------------------------------------------------------------------------


def canonical_json_bytes(value: Any) -> bytes:
    """Canonical UTF-8 JSON for seals and deterministic result comparison."""
    if hasattr(value, "__dataclass_fields__"):
        value = asdict(value)
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def write_json(path: str | Path, value: Any) -> None:
    Path(path).write_bytes(canonical_json_bytes(value))


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else math.nan


def _rms(values: Sequence[float]) -> float:
    return math.sqrt(sum(value * value for value in values) / len(values)) if values else math.nan


def _wrap_angle(value: float) -> float:
    return (value + math.pi) % TAU - math.pi


def _distance(left: Point2, right: Point2) -> float:
    return math.hypot(left[0] - right[0], left[1] - right[1])


def _linear_interpolate(x: Sequence[float], y: Sequence[float], target: float) -> float:
    if len(x) != len(y) or not x:
        raise ValueError("invalid interpolation data")
    if target <= x[0]:
        return float(y[0])
    if target >= x[-1]:
        return float(y[-1])
    right = bisect.bisect_right(x, target)
    left = right - 1
    width = x[right] - x[left]
    if width <= 0.0:
        return float(y[left])
    fraction = (target - x[left]) / width
    return float(y[left] + fraction * (y[right] - y[left]))


def _round_float(value: float, digits: int = 15) -> float:
    rounded = round(float(value), digits)
    return 0.0 if rounded == -0.0 else rounded


def _quantile(values: Sequence[float], q: float) -> float:
    if not values:
        return math.nan
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = q * (len(ordered) - 1)
    left = int(math.floor(position))
    right = min(left + 1, len(ordered) - 1)
    weight = position - left
    return ordered[left] * (1.0 - weight) + ordered[right] * weight


# ---------------------------------------------------------------------------
# Frozen configuration
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class StereoCordonConfig:
    zero_scan_samples: int = 16001
    zero_bisection_iterations: int = 48
    curve_samples: int = 257
    arc_samples: int = 256
    phase_candidates: tuple[float, ...] = (
        0.0,
        0.0625,
        0.125,
        0.1875,
        0.25,
        0.3125,
        0.375,
        0.4375,
        0.5,
    )
    minimum_loop_windows: int = 4
    minimum_decoded_cordons: int = 3
    minimum_cordon_pass_fraction: float = 0.60
    phase_score_pass: float = 0.55
    phase_balance_pass: float = 0.75
    phase_winding_tolerance: float = 0.15
    family_raw_closure_median_limit: float = 0.24
    per_loop_raw_closure_limit: float = 0.36
    family_tangent_profile_limit: float = 0.10
    layer_min: int = 3
    layer_max: int = 8
    tangent_reconstruction_tolerance: float = 0.055
    path_reconstruction_tolerance: float = 0.030
    reconstructed_closure_tolerance: float = 0.050
    readback_tolerance: float = 2e-12
    corruption_detection_floor: float = 1e-3
    numerical_floor: float = 1e-12

    def __post_init__(self) -> None:
        if self.zero_scan_samples < 2001 or self.zero_scan_samples % 2 == 0:
            raise ValueError("zero_scan_samples must be odd and >=2001")
        if self.curve_samples < 65 or self.curve_samples % 2 == 0:
            raise ValueError("curve_samples must be odd and >=65")
        if self.arc_samples < 64 or self.arc_samples & (self.arc_samples - 1):
            raise ValueError("arc_samples must be a power of two >=64")
        if tuple(sorted(self.phase_candidates)) != self.phase_candidates:
            raise ValueError("phase_candidates must be increasing")
        if not self.phase_candidates or self.phase_candidates[0] < 0.0 or self.phase_candidates[-1] > 0.5:
            raise ValueError("phase candidates must lie in [0,0.5]")
        if not (1 <= self.layer_min <= self.layer_max):
            raise ValueError("invalid layer range")
        if 2**self.layer_max > self.arc_samples:
            raise ValueError("maximum word length cannot exceed arc_samples")
        if not (0.0 < self.minimum_cordon_pass_fraction <= 1.0):
            raise ValueError("invalid pass fraction")


def frozen_config() -> StereoCordonConfig:
    return StereoCordonConfig()


# ---------------------------------------------------------------------------
# Public data objects
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ZeroPort:
    time: float
    orientation: int
    slope: float


@dataclass(frozen=True, slots=True)
class LoopWindow:
    index: int
    start: float
    middle: float
    end: float
    orientation: int
    local_period: float


@dataclass(frozen=True, slots=True)
class PhaseCandidateReport:
    fraction_of_local_period: float
    median_score: float
    median_balance: float
    median_raw_closure: float
    median_abs_winding: float


@dataclass(frozen=True, slots=True)
class LayerReconstruction:
    layer: int
    word_length: int
    maximum_harmonic: int
    tangent_error: float
    path_error: float
    closure_error: float
    curvature_tail_fraction: float
    pass_gate: bool


@dataclass(frozen=True, slots=True)
class QuaternaryStrand:
    alphabet: str
    word: str
    phase_residuals: tuple[float, ...]
    reverse_complement_word: str
    reverse_complement_residuals: tuple[float, ...]
    forward_decode_error: float
    reverse_complement_readback_error: float
    involution_exact: bool
    curvature_readback_error: float


@dataclass(frozen=True, slots=True)
class CordonCertificate:
    schema: str
    model_name: str
    source_alias: str
    loop_index: int
    orientation: int
    start_port: float
    middle_port: float
    end_port: float
    tempo_period: float
    phase_fraction: float
    phase_score: float
    stereo_balance: float
    raw_closure_debt: float
    winding: float
    circumference: float
    oriented_area: float
    absolute_action: float
    selected_layer: int
    word_length: int
    points_per_length: float
    normalized_curvature_mean: float
    curvature_fourier: tuple[tuple[float, float], ...]
    layer_results: tuple[LayerReconstruction, ...]
    strand: QuaternaryStrand
    status: str
    integrity_address_sha256: str


@dataclass(frozen=True, slots=True)
class SignalFamilyReport:
    schema: str
    model_name: str
    source_alias: str
    public_source_type: str
    zero_port_count: int
    loop_window_count: int
    selected_phase_fraction: float | None
    phase_candidates: tuple[PhaseCandidateReport, ...]
    decoded_cordon_count: int
    decoded_pass_fraction: float
    median_raw_closure_debt: float | None
    median_stereo_balance: float | None
    median_family_profile_distance: float | None
    maximum_family_profile_distance: float | None
    layer_histogram: tuple[tuple[int, int], ...]
    representative_certificates: tuple[CordonCertificate, ...]
    status: str
    route_reasons: tuple[str, ...]


@dataclass(slots=True)
class _CurveObservation:
    points: list[Point2]
    phase_fraction: float
    score: float
    balance: float
    raw_closure: float
    winding: float
    local_period: float


@dataclass(slots=True)
class _CordonAnalysis:
    certificate: CordonCertificate
    normalized_curvature: tuple[float, ...]
    tangent_profile: tuple[float, ...]


@dataclass(slots=True)
class FamilyAnalysis:
    report: SignalFamilyReport
    cordons: tuple[_CordonAnalysis, ...]


# ---------------------------------------------------------------------------
# Zero ports and loop windows
# ---------------------------------------------------------------------------


def detect_transverse_zero_ports(
    oracle: ScalarOracle,
    start: float,
    end: float,
    config: StereoCordonConfig | None = None,
) -> tuple[ZeroPort, ...]:
    cfg = config or frozen_config()
    if not (math.isfinite(start) and math.isfinite(end) and end > start):
        raise ValueError("invalid observation interval")

    count = cfg.zero_scan_samples
    times = [start + (end - start) * index / (count - 1) for index in range(count)]
    values = [float(oracle(time)) for time in times]
    if any(not math.isfinite(value) for value in values):
        raise ValueError("oracle produced non-finite value")

    roots: list[float] = []
    grid_step = (end - start) / (count - 1)
    for index in range(count - 1):
        left_t, right_t = times[index], times[index + 1]
        left_v, right_v = values[index], values[index + 1]
        if left_v == 0.0:
            candidate = left_t
        elif left_v * right_v < 0.0:
            lo_t, hi_t = left_t, right_t
            lo_v, hi_v = left_v, right_v
            for _ in range(cfg.zero_bisection_iterations):
                mid_t = 0.5 * (lo_t + hi_t)
                mid_v = float(oracle(mid_t))
                if lo_v * mid_v <= 0.0:
                    hi_t, hi_v = mid_t, mid_v
                else:
                    lo_t, lo_v = mid_t, mid_v
            candidate = 0.5 * (lo_t + hi_t)
        else:
            continue
        if roots and abs(candidate - roots[-1]) <= 2.0 * grid_step:
            continue
        roots.append(candidate)

    derivative_step = max((end - start) * 1e-7, grid_step * 0.05, 1e-8)
    ports: list[ZeroPort] = []
    for root in roots:
        if root - derivative_step <= start or root + derivative_step >= end:
            continue
        left = float(oracle(root - derivative_step))
        right = float(oracle(root + derivative_step))
        if left * right >= 0.0:
            continue
        slope = (right - left) / (2.0 * derivative_step)
        if abs(slope) <= cfg.numerical_floor:
            continue
        ports.append(
            ZeroPort(
                time=_round_float(root),
                orientation=1 if slope > 0.0 else -1,
                slope=_round_float(slope),
            )
        )
    return tuple(ports)


def build_same_orientation_loops(ports: Sequence[ZeroPort]) -> tuple[LoopWindow, ...]:
    loops: list[LoopWindow] = []
    for index in range(len(ports) - 2):
        first, middle, last = ports[index], ports[index + 1], ports[index + 2]
        if first.orientation != last.orientation or first.orientation == middle.orientation:
            continue
        period = last.time - first.time
        if period <= 0.0:
            continue
        loops.append(
            LoopWindow(
                index=index,
                start=first.time,
                middle=middle.time,
                end=last.time,
                orientation=first.orientation,
                local_period=period,
            )
        )
    return tuple(loops)


def _eligible_loops(
    loops: Sequence[LoopWindow],
    domain_start: float,
    domain_end: float,
    config: StereoCordonConfig,
) -> tuple[LoopWindow, ...]:
    maximum_fraction = max(config.phase_candidates)
    output = []
    for loop in loops:
        margin = 0.5 * maximum_fraction * loop.local_period
        if loop.start - margin <= domain_start or loop.end + margin >= domain_end:
            continue
        output.append(loop)
    return tuple(output)


# ---------------------------------------------------------------------------
# Stereo faces and phase selection
# ---------------------------------------------------------------------------


def _covariance_balance(points: Sequence[Point2], floor: float) -> tuple[float, float]:
    mean_x = _mean([point[0] for point in points])
    mean_y = _mean([point[1] for point in points])
    xx = _mean([(point[0] - mean_x) ** 2 for point in points])
    yy = _mean([(point[1] - mean_y) ** 2 for point in points])
    xy = _mean([(point[0] - mean_x) * (point[1] - mean_y) for point in points])
    trace = xx + yy
    determinant = max(0.0, xx * yy - xy * xy)
    balance = 4.0 * determinant / (trace * trace) if trace > floor else 0.0
    return min(1.0, max(0.0, balance)), math.sqrt(max(trace, 0.0))


def _winding_number(points: Sequence[Point2]) -> float:
    body = points[:-1] if len(points) > 1 else points
    center_x = _mean([point[0] for point in body])
    center_y = _mean([point[1] for point in body])
    angles = [math.atan2(point[1] - center_y, point[0] - center_x) for point in points]
    total = sum(_wrap_angle(right - left) for left, right in zip(angles, angles[1:]))
    return total / TAU


def build_stereo_observation(
    oracle: ScalarOracle,
    loop: LoopWindow,
    phase_fraction: float,
    config: StereoCordonConfig | None = None,
    *,
    shift_mode: str = "local",
    global_period: float | None = None,
) -> _CurveObservation:
    cfg = config or frozen_config()
    if shift_mode not in {"local", "global"}:
        raise ValueError("shift_mode must be local or global")
    period = loop.local_period if shift_mode == "local" else float(global_period)
    separation = phase_fraction * period
    times = [
        loop.start + (loop.end - loop.start) * index / (cfg.curve_samples - 1)
        for index in range(cfg.curve_samples)
    ]
    points: list[Point2] = []
    for time in times:
        left = float(oracle(time - 0.5 * separation))
        right = float(oracle(time + 0.5 * separation))
        common_face = 0.5 * (right + left)
        differential_face = 0.5 * (right - left)
        points.append((common_face, differential_face))

    mean_x = _mean([point[0] for point in points])
    mean_y = _mean([point[1] for point in points])
    points = [(point[0] - mean_x, point[1] - mean_y) for point in points]
    balance, scale = _covariance_balance(points, cfg.numerical_floor)
    raw_closure = _distance(points[0], points[-1]) / max(scale, cfg.numerical_floor)
    winding = _winding_number(points)
    winding_quality = math.exp(-((abs(winding) - 1.0) / 0.25) ** 2)
    score = balance * math.exp(-2.5 * raw_closure) * winding_quality
    return _CurveObservation(
        points=points,
        phase_fraction=phase_fraction,
        score=score,
        balance=balance,
        raw_closure=raw_closure,
        winding=winding,
        local_period=period,
    )


def evaluate_phase_candidates(
    oracle: ScalarOracle,
    loops: Sequence[LoopWindow],
    config: StereoCordonConfig | None = None,
    *,
    shift_mode: str = "local",
) -> tuple[PhaseCandidateReport, ...]:
    cfg = config or frozen_config()
    if not loops:
        return tuple()
    global_period = median(loop.local_period for loop in loops)
    reports: list[PhaseCandidateReport] = []
    for fraction in cfg.phase_candidates:
        observations = [
            build_stereo_observation(
                oracle,
                loop,
                fraction,
                cfg,
                shift_mode=shift_mode,
                global_period=global_period,
            )
            for loop in loops
        ]
        reports.append(
            PhaseCandidateReport(
                fraction_of_local_period=fraction,
                median_score=_round_float(median(item.score for item in observations)),
                median_balance=_round_float(median(item.balance for item in observations)),
                median_raw_closure=_round_float(median(item.raw_closure for item in observations)),
                median_abs_winding=_round_float(median(abs(item.winding) for item in observations)),
            )
        )
    return tuple(reports)


def select_phase_candidate(reports: Sequence[PhaseCandidateReport]) -> PhaseCandidateReport:
    if not reports:
        raise ValueError("cannot select phase without candidate reports")
    return max(
        reports,
        key=lambda report: (
            report.median_score,
            -abs(report.fraction_of_local_period - 0.25),
        ),
    )


# ---------------------------------------------------------------------------
# Curve closure, arc length, curvature and reconstruction
# ---------------------------------------------------------------------------


def _close_small_drift(points: Sequence[Point2]) -> tuple[list[Point2], float]:
    if len(points) < 3:
        raise ValueError("curve requires at least three points")
    drift_x = points[-1][0] - points[0][0]
    drift_y = points[-1][1] - points[0][1]
    corrected: list[Point2] = []
    for index, point in enumerate(points):
        fraction = index / (len(points) - 1)
        corrected.append(
            (
                point[0] - points[0][0] - fraction * drift_x,
                point[1] - points[0][1] - fraction * drift_y,
            )
        )
    return corrected, math.hypot(drift_x, drift_y)


def _resample_closed_curve(points: Sequence[Point2], count: int) -> tuple[list[Point2], float]:
    cumulative = [0.0]
    for left, right in zip(points, points[1:]):
        cumulative.append(cumulative[-1] + _distance(left, right))
    circumference = cumulative[-1]
    if circumference <= 1e-15:
        raise ValueError("collapsed curve")
    output: list[Point2] = []
    for index in range(count):
        target = circumference * index / count
        segment = bisect.bisect_right(cumulative, target) - 1
        segment = max(0, min(segment, len(points) - 2))
        width = cumulative[segment + 1] - cumulative[segment]
        fraction = 0.0 if width <= 1e-15 else (target - cumulative[segment]) / width
        left, right = points[segment], points[segment + 1]
        output.append(
            (
                left[0] + fraction * (right[0] - left[0]),
                left[1] + fraction * (right[1] - left[1]),
            )
        )
    return output, circumference


def _polygon_area(points: Sequence[Point2]) -> float:
    return 0.5 * sum(
        points[index][0] * points[(index + 1) % len(points)][1]
        - points[(index + 1) % len(points)][0] * points[index][1]
        for index in range(len(points))
    )


def _tangent_curvature(
    points: Sequence[Point2],
) -> tuple[list[float], list[float], list[float], float, list[Point2]]:
    count = len(points)
    angles: list[float] = []
    for index in range(count):
        previous = points[(index - 1) % count]
        following = points[(index + 1) % count]
        angles.append(math.atan2(following[1] - previous[1], following[0] - previous[0]))
    turns = [_wrap_angle(angles[(index + 1) % count] - angles[index]) for index in range(count)]
    winding = sum(turns) / TAU
    normalized_curvature = [turn * count for turn in turns]

    initial = angles[0]
    reference_path: list[Point2] = [(0.0, 0.0)]
    for angle in angles:
        relative = _wrap_angle(angle - initial)
        reference_path.append(
            (
                reference_path[-1][0] + math.cos(relative) / count,
                reference_path[-1][1] + math.sin(relative) / count,
            )
        )
    return angles, turns, normalized_curvature, winding, reference_path


def _fourier_coefficients(values: Sequence[float], maximum_harmonic: int) -> tuple[float, tuple[tuple[float, float], ...]]:
    count = len(values)
    mean_value = _mean(values)
    coefficients: list[tuple[float, float]] = []
    for harmonic in range(1, maximum_harmonic + 1):
        cosine = 2.0 / count * sum(
            value * math.cos(TAU * harmonic * index / count)
            for index, value in enumerate(values)
        )
        sine = 2.0 / count * sum(
            value * math.sin(TAU * harmonic * index / count)
            for index, value in enumerate(values)
        )
        coefficients.append((cosine, sine))
    return mean_value, tuple(coefficients)


def _reconstruct_fourier(
    mean_value: float,
    coefficients: Sequence[tuple[float, float]],
    count: int,
    maximum_harmonic: int | None = None,
) -> list[float]:
    limit = len(coefficients) if maximum_harmonic is None else min(maximum_harmonic, len(coefficients))
    return [
        mean_value
        + sum(
            coefficients[harmonic - 1][0] * math.cos(TAU * harmonic * index / count)
            + coefficients[harmonic - 1][1] * math.sin(TAU * harmonic * index / count)
            for harmonic in range(1, limit + 1)
        )
        for index in range(count)
    ]


def _path_from_curvature(curvature: Sequence[float]) -> tuple[list[float], list[Point2], float]:
    count = len(curvature)
    angle = 0.0
    angles: list[float] = []
    path: list[Point2] = [(0.0, 0.0)]
    for value in curvature:
        angles.append(angle)
        path.append(
            (
                path[-1][0] + math.cos(angle) / count,
                path[-1][1] + math.sin(angle) / count,
            )
        )
        angle += value / count
    return angles, path, angle


def _normalize_path_for_comparison(path: Sequence[Point2]) -> list[Point2]:
    count = len(path)
    drift_x = path[-1][0] - path[0][0]
    drift_y = path[-1][1] - path[0][1]
    corrected = [
        (
            point[0] - path[0][0] - index / (count - 1) * drift_x,
            point[1] - path[0][1] - index / (count - 1) * drift_y,
        )
        for index, point in enumerate(path)
    ]
    center_x = _mean([point[0] for point in corrected])
    center_y = _mean([point[1] for point in corrected])
    return [(point[0] - center_x, point[1] - center_y) for point in corrected]


def _relative_path_error(reference: Sequence[Point2], reconstructed: Sequence[Point2]) -> float:
    if len(reference) != len(reconstructed):
        raise ValueError("path lengths do not match")
    left = _normalize_path_for_comparison(reference)
    right = _normalize_path_for_comparison(reconstructed)
    scale = math.sqrt(_mean([point[0] ** 2 + point[1] ** 2 for point in left]))
    error = math.sqrt(
        _mean(
            [
                (left[index][0] - right[index][0]) ** 2
                + (left[index][1] - right[index][1]) ** 2
                for index in range(len(left))
            ]
        )
    )
    return error / max(scale, 1e-15)


def _tangent_profile_from_curvature(curvature: Sequence[float]) -> tuple[float, ...]:
    count = len(curvature)
    angle = 0.0
    output: list[float] = []
    for value in curvature:
        output.append(angle)
        angle += value / count
    return tuple(output)


def tangent_profile_distance(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("tangent profiles must have equal non-zero length")
    return math.sqrt(
        _mean(
            [
                (
                    (math.cos(left[index]) - math.cos(right[index])) ** 2
                    + (math.sin(left[index]) - math.sin(right[index])) ** 2
                )
                / 2.0
                for index in range(len(left))
            ]
        )
    )


def _tangent_reconstruction_error(reference_curvature: Sequence[float], reconstructed_curvature: Sequence[float]) -> float:
    return tangent_profile_distance(
        _tangent_profile_from_curvature(reference_curvature),
        _tangent_profile_from_curvature(reconstructed_curvature),
    )


def _curvature_tail_fraction(
    curvature: Sequence[float],
    mean_value: float,
    coefficients: Sequence[tuple[float, float]],
    maximum_harmonic: int,
) -> float:
    reconstructed = _reconstruct_fourier(mean_value, coefficients, len(curvature), maximum_harmonic)
    numerator = sum((left - right) ** 2 for left, right in zip(curvature, reconstructed))
    denominator = sum(value * value for value in curvature)
    return numerator / denominator if denominator > 1e-30 else 0.0


# ---------------------------------------------------------------------------
# Quaternary execution strand and dual readback
# ---------------------------------------------------------------------------


_SYMBOLS = ("A", "C", "T", "G")
_CENTERS = {"A": 0.0, "C": 0.5 * math.pi, "T": math.pi, "G": -0.5 * math.pi}
_COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C"}


def encode_quaternary_angles(angles: Sequence[float]) -> tuple[str, tuple[float, ...]]:
    word: list[str] = []
    residuals: list[float] = []
    for angle in angles:
        quarter = int(math.floor((angle + 0.25 * math.pi) / (0.5 * math.pi))) % 4
        symbol = _SYMBOLS[quarter]
        residual = _wrap_angle(angle - _CENTERS[symbol])
        if not (-0.25 * math.pi - 1e-12 <= residual <= 0.25 * math.pi + 1e-12):
            raise AssertionError("sector residual outside canonical interval")
        word.append(symbol)
        residuals.append(_round_float(residual))
    return "".join(word), tuple(residuals)


def reverse_complement_strand(
    word: str,
    residuals: Sequence[float],
) -> tuple[str, tuple[float, ...]]:
    if len(word) != len(residuals):
        raise ValueError("word and residual lengths differ")
    return (
        "".join(_COMPLEMENT[symbol] for symbol in reversed(word)),
        tuple(reversed(tuple(float(value) for value in residuals))),
    )


def decode_quaternary_strand(
    word: str,
    residuals: Sequence[float],
    circumference: float = 1.0,
) -> tuple[tuple[float, ...], tuple[Point2, ...]]:
    if not word or len(word) != len(residuals):
        raise ValueError("invalid strand")
    step = circumference / len(word)
    angles: list[float] = []
    path: list[Point2] = [(0.0, 0.0)]
    for symbol, residual in zip(word, residuals):
        if symbol not in _CENTERS:
            raise ValueError("unknown quaternary symbol")
        angle = _CENTERS[symbol] + float(residual)
        angles.append(angle)
        path.append(
            (
                path[-1][0] + step * math.cos(angle),
                path[-1][1] + step * math.sin(angle),
            )
        )
    return tuple(angles), tuple(path)


def _relative_point_rms(left: Sequence[Point2], right: Sequence[Point2]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("point paths must have equal non-zero length")
    scale = math.sqrt(_mean([point[0] ** 2 + point[1] ** 2 for point in left]))
    return math.sqrt(
        _mean(
            [
                (left[index][0] - right[index][0]) ** 2
                + (left[index][1] - right[index][1]) ** 2
                for index in range(len(left))
            ]
        )
    ) / max(scale, 1e-15)


def build_quaternary_strand(
    curvature: Sequence[float],
    circumference: float,
) -> QuaternaryStrand:
    angles, reference_path, _ = _path_from_curvature(curvature)
    word, residuals = encode_quaternary_angles(angles)
    reverse_word, reverse_residuals = reverse_complement_strand(word, residuals)
    decoded_angles, decoded_path = decode_quaternary_strand(word, residuals, circumference=1.0)
    _, reverse_path = decode_quaternary_strand(reverse_word, reverse_residuals, circumference=1.0)

    forward_error = _relative_point_rms(reference_path, decoded_path)
    reverse_back = tuple(
        (
            reverse_path[len(word) - index][0] - reverse_path[-1][0],
            reverse_path[len(word) - index][1] - reverse_path[-1][1],
        )
        for index in range(len(word) + 1)
    )
    reverse_error = _relative_point_rms(decoded_path, reverse_back)
    twice_word, twice_residuals = reverse_complement_strand(reverse_word, reverse_residuals)
    involution = twice_word == word and twice_residuals == residuals

    decoded_curvature = [
        _wrap_angle(decoded_angles[(index + 1) % len(decoded_angles)] - decoded_angles[index])
        * len(decoded_angles)
        for index in range(len(decoded_angles))
    ]
    curvature_error = _rms(
        [left - right for left, right in zip(curvature, decoded_curvature)]
    ) / max(_rms(curvature), 1e-15)

    return QuaternaryStrand(
        alphabet="A=+H,C=+V,T=-H,G=-V",
        word=word,
        phase_residuals=residuals,
        reverse_complement_word=reverse_word,
        reverse_complement_residuals=reverse_residuals,
        forward_decode_error=_round_float(forward_error),
        reverse_complement_readback_error=_round_float(reverse_error),
        involution_exact=involution,
        curvature_readback_error=_round_float(curvature_error),
    )


def corrupt_quaternary_symbol(strand: QuaternaryStrand, index: int = 0) -> tuple[str, tuple[float, ...]]:
    if not strand.word:
        raise ValueError("empty strand")
    position = index % len(strand.word)
    symbol = strand.word[position]
    replacement = _SYMBOLS[(_SYMBOLS.index(symbol) + 1) % len(_SYMBOLS)]
    return strand.word[:position] + replacement + strand.word[position + 1 :], strand.phase_residuals


# ---------------------------------------------------------------------------
# One cordon and a family of cordons
# ---------------------------------------------------------------------------


def _analyze_cordon(
    source_alias: str,
    loop: LoopWindow,
    observation: _CurveObservation,
    config: StereoCordonConfig,
) -> _CordonAnalysis | None:
    if observation.raw_closure > config.per_loop_raw_closure_limit:
        return None
    if observation.balance < 0.35:
        return None
    if abs(abs(observation.winding) - 1.0) > 0.30:
        return None

    corrected, raw_drift = _close_small_drift(observation.points)
    resampled, circumference = _resample_closed_curve(corrected, config.arc_samples)
    _, _, curvature, winding, reference_path = _tangent_curvature(resampled)
    mean_curvature, coefficients = _fourier_coefficients(curvature, config.arc_samples // 2 - 1)

    layer_results: list[LayerReconstruction] = []
    selected: LayerReconstruction | None = None
    for layer in range(config.layer_min, config.layer_max + 1):
        maximum_harmonic = min(2 ** (layer - 1) - 1, len(coefficients))
        reconstructed_curvature = _reconstruct_fourier(
            mean_curvature,
            coefficients,
            config.arc_samples,
            maximum_harmonic,
        )
        _, reconstructed_path, _ = _path_from_curvature(reconstructed_curvature)
        tangent_error = _tangent_reconstruction_error(curvature, reconstructed_curvature)
        path_error = _relative_path_error(reference_path, reconstructed_path)
        closure_error = math.hypot(reconstructed_path[-1][0], reconstructed_path[-1][1])
        tail = _curvature_tail_fraction(curvature, mean_curvature, coefficients, maximum_harmonic)
        passed = (
            tangent_error <= config.tangent_reconstruction_tolerance
            and path_error <= config.path_reconstruction_tolerance
            and closure_error <= config.reconstructed_closure_tolerance
        )
        result = LayerReconstruction(
            layer=layer,
            word_length=2**layer,
            maximum_harmonic=maximum_harmonic,
            tangent_error=_round_float(tangent_error),
            path_error=_round_float(path_error),
            closure_error=_round_float(closure_error),
            curvature_tail_fraction=_round_float(tail),
            pass_gate=passed,
        )
        layer_results.append(result)
        if selected is None and passed:
            selected = result

    if selected is None:
        return None

    word_length = selected.word_length
    selected_curvature = _reconstruct_fourier(
        mean_curvature,
        coefficients,
        word_length,
        selected.maximum_harmonic,
    )
    strand = build_quaternary_strand(selected_curvature, circumference)
    if (
        strand.forward_decode_error > config.readback_tolerance
        or strand.reverse_complement_readback_error > config.readback_tolerance
        or not strand.involution_exact
        or strand.curvature_readback_error > 5e-12
    ):
        return None

    area = _polygon_area(resampled)
    center_x = _mean([point[0] for point in resampled])
    center_y = _mean([point[1] for point in resampled])
    radii = [math.hypot(point[0] - center_x, point[1] - center_y) for point in resampled]
    absolute_action = circumference * _rms(radii)
    selected_coefficients = tuple(
        (_round_float(left), _round_float(right))
        for left, right in coefficients[: selected.maximum_harmonic]
    )

    provisional = CordonCertificate(
        schema=SCHEMA,
        model_name=MODEL_NAME,
        source_alias=source_alias,
        loop_index=loop.index,
        orientation=loop.orientation,
        start_port=_round_float(loop.start),
        middle_port=_round_float(loop.middle),
        end_port=_round_float(loop.end),
        tempo_period=_round_float(loop.local_period),
        phase_fraction=_round_float(observation.phase_fraction),
        phase_score=_round_float(observation.score),
        stereo_balance=_round_float(observation.balance),
        raw_closure_debt=_round_float(observation.raw_closure),
        winding=_round_float(winding),
        circumference=_round_float(circumference),
        oriented_area=_round_float(area),
        absolute_action=_round_float(absolute_action),
        selected_layer=selected.layer,
        word_length=word_length,
        points_per_length=_round_float(word_length / circumference),
        normalized_curvature_mean=_round_float(mean_curvature),
        curvature_fourier=selected_coefficients,
        layer_results=tuple(layer_results),
        strand=strand,
        status="PASS_SELF_DECODING_STEREO_CORDON",
        integrity_address_sha256="",
    )
    digest = sha256_bytes(canonical_json_bytes(asdict(provisional)))
    certificate = replace(provisional, integrity_address_sha256=digest)
    return _CordonAnalysis(
        certificate=certificate,
        normalized_curvature=tuple(curvature),
        tangent_profile=_tangent_profile_from_curvature(curvature),
    )


def _pairwise_profile_distances(cordons: Sequence[_CordonAnalysis]) -> list[float]:
    distances: list[float] = []
    for left_index in range(len(cordons)):
        for right_index in range(left_index + 1, len(cordons)):
            distances.append(
                tangent_profile_distance(
                    cordons[left_index].tangent_profile,
                    cordons[right_index].tangent_profile,
                )
            )
    return distances


def _medoid(cordons: Sequence[_CordonAnalysis]) -> _CordonAnalysis:
    if not cordons:
        raise ValueError("cannot choose medoid of empty family")
    if len(cordons) == 1:
        return cordons[0]
    scores: list[tuple[float, int]] = []
    for index, candidate in enumerate(cordons):
        distances = [
            tangent_profile_distance(candidate.tangent_profile, other.tangent_profile)
            for other_index, other in enumerate(cordons)
            if other_index != index
        ]
        scores.append((_mean(distances), index))
    _, selected = min(scores)
    return cordons[selected]


def analyze_signal_family(
    source_alias: str,
    oracle: ScalarOracle,
    start: float,
    end: float,
    config: StereoCordonConfig | None = None,
    *,
    shift_mode: str = "local",
) -> FamilyAnalysis:
    cfg = config or frozen_config()
    ports = detect_transverse_zero_ports(oracle, start, end, cfg)
    loops = _eligible_loops(build_same_orientation_loops(ports), start, end, cfg)
    route_reasons: list[str] = []

    if len(ports) < 3:
        report = SignalFamilyReport(
            schema=SCHEMA,
            model_name=MODEL_NAME,
            source_alias=source_alias,
            public_source_type="OPAQUE_SCALAR_ORACLE",
            zero_port_count=len(ports),
            loop_window_count=0,
            selected_phase_fraction=None,
            phase_candidates=tuple(),
            decoded_cordon_count=0,
            decoded_pass_fraction=0.0,
            median_raw_closure_debt=None,
            median_stereo_balance=None,
            median_family_profile_distance=None,
            maximum_family_profile_distance=None,
            layer_histogram=tuple(),
            representative_certificates=tuple(),
            status="ROUTE_NO_TRANSVERSE_ZERO_PORT_FAMILY",
            route_reasons=("NO_TRANSVERSE_ZERO_PORT_FAMILY",),
        )
        return FamilyAnalysis(report=report, cordons=tuple())

    if len(loops) < cfg.minimum_loop_windows:
        report = SignalFamilyReport(
            schema=SCHEMA,
            model_name=MODEL_NAME,
            source_alias=source_alias,
            public_source_type="OPAQUE_SCALAR_ORACLE",
            zero_port_count=len(ports),
            loop_window_count=len(loops),
            selected_phase_fraction=None,
            phase_candidates=tuple(),
            decoded_cordon_count=0,
            decoded_pass_fraction=0.0,
            median_raw_closure_debt=None,
            median_stereo_balance=None,
            median_family_profile_distance=None,
            maximum_family_profile_distance=None,
            layer_histogram=tuple(),
            representative_certificates=tuple(),
            status="ROUTE_INSUFFICIENT_ZERO_BOUND_LOOPS",
            route_reasons=("INSUFFICIENT_ZERO_BOUND_LOOPS",),
        )
        return FamilyAnalysis(report=report, cordons=tuple())

    phase_reports = evaluate_phase_candidates(oracle, loops, cfg, shift_mode=shift_mode)
    selected_phase = select_phase_candidate(phase_reports)
    if selected_phase.median_score < cfg.phase_score_pass:
        route_reasons.append("STEREO_PHASE_SCORE_BELOW_GATE")
    if selected_phase.median_balance < cfg.phase_balance_pass:
        route_reasons.append("STEREO_FACES_NOT_INDEPENDENT_ENOUGH")
    if abs(selected_phase.median_abs_winding - 1.0) > cfg.phase_winding_tolerance:
        route_reasons.append("NO_STABLE_SINGLE_WINDING")
    if selected_phase.median_raw_closure > cfg.family_raw_closure_median_limit:
        route_reasons.append("RAW_CLOSURE_DEBT_TOO_LARGE")

    global_period = median(loop.local_period for loop in loops)
    observations = [
        build_stereo_observation(
            oracle,
            loop,
            selected_phase.fraction_of_local_period,
            cfg,
            shift_mode=shift_mode,
            global_period=global_period,
        )
        for loop in loops
    ]
    analyses: list[_CordonAnalysis] = []
    for loop, observation in zip(loops, observations):
        analysis = _analyze_cordon(source_alias, loop, observation, cfg)
        if analysis is not None:
            analyses.append(analysis)

    pass_fraction = len(analyses) / len(loops) if loops else 0.0
    if len(analyses) < cfg.minimum_decoded_cordons:
        route_reasons.append("TOO_FEW_SELF_DECODING_CORDONS")
    if pass_fraction < cfg.minimum_cordon_pass_fraction:
        route_reasons.append("CORDON_PASS_FRACTION_TOO_LOW")

    all_distances: list[float] = []
    representatives: list[CordonCertificate] = []
    for orientation in (-1, 1):
        group = [item for item in analyses if item.certificate.orientation == orientation]
        if not group:
            continue
        distances = _pairwise_profile_distances(group)
        all_distances.extend(distances)
        representatives.append(_medoid(group).certificate)
        if distances and median(distances) > cfg.family_tangent_profile_limit:
            route_reasons.append(f"INCONSISTENT_CORDON_FAMILY_ORIENTATION_{orientation:+d}")

    layer_counts: dict[int, int] = {}
    for analysis in analyses:
        layer = analysis.certificate.selected_layer
        layer_counts[layer] = layer_counts.get(layer, 0) + 1

    status = (
        "PASS_ZERO_RELATIVE_SELF_DECODING_STEREO_CORDON_FAMILY"
        if not route_reasons
        else "ROUTE_STEREO_CORDON_FAMILY_NOT_IDENTIFIED"
    )
    report = SignalFamilyReport(
        schema=SCHEMA,
        model_name=MODEL_NAME,
        source_alias=source_alias,
        public_source_type="OPAQUE_SCALAR_ORACLE",
        zero_port_count=len(ports),
        loop_window_count=len(loops),
        selected_phase_fraction=selected_phase.fraction_of_local_period,
        phase_candidates=phase_reports,
        decoded_cordon_count=len(analyses),
        decoded_pass_fraction=_round_float(pass_fraction),
        median_raw_closure_debt=_round_float(median(item.raw_closure for item in observations)),
        median_stereo_balance=_round_float(median(item.balance for item in observations)),
        median_family_profile_distance=(
            _round_float(median(all_distances)) if all_distances else 0.0
        ),
        maximum_family_profile_distance=(
            _round_float(max(all_distances)) if all_distances else 0.0
        ),
        layer_histogram=tuple(sorted(layer_counts.items())),
        representative_certificates=tuple(representatives),
        status=status,
        route_reasons=tuple(dict.fromkeys(route_reasons)),
    )
    return FamilyAnalysis(report=report, cordons=tuple(analyses))


def compare_local_and_global_phase_shift(
    source_alias: str,
    oracle: ScalarOracle,
    start: float,
    end: float,
    config: StereoCordonConfig | None = None,
) -> dict[str, Any]:
    cfg = config or frozen_config()
    ports = detect_transverse_zero_ports(oracle, start, end, cfg)
    loops = _eligible_loops(build_same_orientation_loops(ports), start, end, cfg)
    if len(loops) < cfg.minimum_loop_windows:
        return {
            "source_alias": source_alias,
            "status": "ROUTE_INSUFFICIENT_ZERO_BOUND_LOOPS",
        }
    local = select_phase_candidate(evaluate_phase_candidates(oracle, loops, cfg, shift_mode="local"))
    global_ = select_phase_candidate(evaluate_phase_candidates(oracle, loops, cfg, shift_mode="global"))
    return {
        "source_alias": source_alias,
        "status": "PASS_PHASE_MODE_COMPARISON",
        "local": asdict(local),
        "global": asdict(global_),
        "balance_gain_local_minus_global": _round_float(
            local.median_balance - global_.median_balance
        ),
        "score_gain_local_minus_global": _round_float(
            local.median_score - global_.median_score
        ),
    }


def representative_profile_distance(left: FamilyAnalysis, right: FamilyAnalysis) -> float:
    if not left.cordons or not right.cordons:
        return math.inf
    candidates: list[float] = []
    for orientation in (-1, 1):
        left_group = [item for item in left.cordons if item.certificate.orientation == orientation]
        right_group = [item for item in right.cordons if item.certificate.orientation == orientation]
        if left_group and right_group:
            candidates.append(
                tangent_profile_distance(
                    _medoid(left_group).tangent_profile,
                    _medoid(right_group).tangent_profile,
                )
            )
    return median(candidates) if candidates else math.inf


def certificate_corruption_error(certificate: CordonCertificate) -> float:
    corrupt_word, corrupt_residuals = corrupt_quaternary_symbol(certificate.strand, 0)
    _, original_path = decode_quaternary_strand(
        certificate.strand.word,
        certificate.strand.phase_residuals,
        circumference=1.0,
    )
    _, corrupt_path = decode_quaternary_strand(corrupt_word, corrupt_residuals, circumference=1.0)
    return _relative_point_rms(original_path, corrupt_path)


# ---------------------------------------------------------------------------
# Report conversion
# ---------------------------------------------------------------------------


def family_report_payload(analysis: FamilyAnalysis) -> dict[str, Any]:
    return asdict(analysis.report)


def verify_certificate_integrity(certificate: CordonCertificate) -> bool:
    provisional = replace(certificate, integrity_address_sha256="")
    return sha256_bytes(canonical_json_bytes(asdict(provisional))) == certificate.integrity_address_sha256


__all__ = [
    "SCHEMA",
    "MODEL_NAME",
    "StereoCordonConfig",
    "ZeroPort",
    "LoopWindow",
    "PhaseCandidateReport",
    "LayerReconstruction",
    "QuaternaryStrand",
    "CordonCertificate",
    "SignalFamilyReport",
    "FamilyAnalysis",
    "frozen_config",
    "detect_transverse_zero_ports",
    "build_same_orientation_loops",
    "build_stereo_observation",
    "evaluate_phase_candidates",
    "select_phase_candidate",
    "analyze_signal_family",
    "compare_local_and_global_phase_shift",
    "representative_profile_distance",
    "encode_quaternary_angles",
    "reverse_complement_strand",
    "decode_quaternary_strand",
    "build_quaternary_strand",
    "corrupt_quaternary_symbol",
    "certificate_corruption_error",
    "tangent_profile_distance",
    "verify_certificate_integrity",
    "canonical_json_bytes",
    "write_json",
    "sha256_file",
    "family_report_payload",
]
