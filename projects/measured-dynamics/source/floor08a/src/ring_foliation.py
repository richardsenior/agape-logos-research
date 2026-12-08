from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple
import numpy as np


def theta_grid(n_ring: int) -> np.ndarray:
    return 2.0 * np.pi * np.arange(n_ring, dtype=float) / float(n_ring)


ENV_SCALES = {
    0: (1.00, 0.80, 0.50, 0.30, 0.20),
    1: (1.10, 0.75, 0.55, 0.28, 0.22),
    2: (0.90, 0.90, 0.48, 0.33, 0.18),
    3: (1.20, 0.70, 0.60, 0.30, 0.24),
}


def generate_base_ring(
    n_samples: int,
    environment: int,
    seed: int,
    n_ring: int = 12,
) -> np.ndarray:
    """Continuous latent Fourier ring sampled at a requested resolution."""
    rng = np.random.default_rng(seed)
    theta = theta_grid(n_ring)
    scales = ENV_SCALES[int(environment)]
    x = np.zeros((n_samples, n_ring), dtype=float)
    # Coefficient draws occur before resolution-dependent sensor noise, so the
    # same seed represents the same continuous latent ring at 12 and 24 sites.
    for mode, scale in enumerate(scales, start=1):
        a = rng.normal(0.0, scale, n_samples)
        b = rng.normal(0.0, scale, n_samples)
        x += a[:, None] * np.cos(mode * theta)[None, :]
        x += b[:, None] * np.sin(mode * theta)[None, :]
    x += 0.08 * rng.normal(size=x.shape)
    x = np.tanh(0.52 * x)
    x -= np.mean(x, axis=1, keepdims=True)
    return x


def relational_lift(x: np.ndarray) -> np.ndarray:
    """One vertical floor: a cyclic relation of neighboring ring modes."""
    left = np.roll(x, 1, axis=1)
    right = np.roll(x, -1, axis=1)
    right2 = np.roll(x, -2, axis=1)
    quadratic = x**2 - np.mean(x**2, axis=1, keepdims=True)
    raw = 0.72 * x * right + 0.25 * (right - left) + 0.16 * quadratic + 0.08 * x * right2
    z = np.tanh(raw)
    z -= np.mean(z, axis=1, keepdims=True)
    return z


def build_floors(x0: np.ndarray, n_floors: int) -> List[np.ndarray]:
    floors = [np.asarray(x0, dtype=float)]
    for _ in range(n_floors):
        floors.append(relational_lift(floors[-1]))
    return floors


def harmonic_vector(
    n_ring: int,
    mode: int,
    phase: float,
    kind: str = "cos",
) -> np.ndarray:
    theta = theta_grid(n_ring)
    if kind == "cos":
        q = np.cos(mode * theta + phase)
    elif kind == "sin":
        q = np.sin(mode * theta + phase)
    else:
        raise ValueError(f"unknown harmonic kind: {kind}")
    q -= np.mean(q)
    return q / (np.linalg.norm(q) + 1e-15)


def fit_linear_projection(x: np.ndarray, z: np.ndarray, ridge: float = 1e-7) -> np.ndarray:
    xb = np.column_stack([np.ones(len(x)), x])
    reg = np.eye(xb.shape[1])
    reg[0, 0] = 0.0
    return np.linalg.solve(xb.T @ xb + ridge * reg, xb.T @ z)


def apply_projection_residual(x: np.ndarray, z: np.ndarray, coef: np.ndarray) -> np.ndarray:
    xb = np.column_stack([np.ones(len(x)), x])
    return z - xb @ coef


@dataclass(frozen=True)
class AxisCalibration:
    q_in: np.ndarray
    q_out: np.ndarray
    projection: np.ndarray
    std: float
    amplitude: float


@dataclass(frozen=True)
class GroundTruthCalibration:
    n_ring: int
    floors: Tuple[Tuple[AxisCalibration, ...], ...]


def _axis_blueprint(n_ring: int) -> Tuple[Tuple[Tuple[np.ndarray, np.ndarray, float], ...], ...]:
    # Singular strengths are deliberately separated.  The second axis is real,
    # but weaker; a valid rank detector must preserve it only when it is active.
    return (
        (
            (
                harmonic_vector(n_ring, 2, 0.35, "cos"),
                harmonic_vector(n_ring, 3, 0.20, "sin"),
                0.86,
            ),
            (
                harmonic_vector(n_ring, 4, -0.15, "sin"),
                harmonic_vector(n_ring, 5, -0.30, "cos"),
                0.56,
            ),
        ),
        (
            (
                harmonic_vector(n_ring, 5, 0.05, "cos"),
                harmonic_vector(n_ring, 4, -0.10, "cos"),
                0.76,
            ),
            (
                harmonic_vector(n_ring, 3, 0.55, "sin"),
                harmonic_vector(n_ring, 2, 0.40, "sin"),
                0.58,
            ),
        ),
    )


def calibrate_ground_truth(
    n_ring: int = 12,
    samples_per_environment: int = 10000,
    seed_base: int = 70,
) -> GroundTruthCalibration:
    xs: List[np.ndarray] = []
    f1s: List[np.ndarray] = []
    f2s: List[np.ndarray] = []
    for env in range(4):
        x = generate_base_ring(samples_per_environment, env, seed_base + env, n_ring)
        floors = build_floors(x, 2)
        xs.append(x)
        f1s.append(floors[1])
        f2s.append(floors[2])
    x_all = np.vstack(xs)
    f1_all = np.vstack(f1s)
    f2_all = np.vstack(f2s)
    blue = _axis_blueprint(n_ring)
    calibrated: List[Tuple[AxisCalibration, ...]] = []
    for floor_index, floor_blue in enumerate(blue, start=1):
        base = x_all if floor_index == 1 else np.column_stack([x_all, f1_all])
        floor_data = f1_all if floor_index == 1 else f2_all
        axes: List[AxisCalibration] = []
        for q_in, q_out, amplitude in floor_blue:
            raw = floor_data @ q_in
            projection = fit_linear_projection(base, raw)
            residual = apply_projection_residual(base, raw, projection)
            axes.append(
                AxisCalibration(
                    q_in=q_in,
                    q_out=q_out,
                    projection=projection,
                    std=float(np.std(residual) + 1e-12),
                    amplitude=float(amplitude),
                )
            )
        calibrated.append(tuple(axes))
    return GroundTruthCalibration(n_ring=n_ring, floors=tuple(calibrated))


def calibration_to_json(cal: GroundTruthCalibration) -> dict:
    return {
        "n_ring": cal.n_ring,
        "floors": [
            [
                {
                    "q_in": a.q_in.tolist(),
                    "q_out": a.q_out.tolist(),
                    "projection": a.projection.tolist(),
                    "std": a.std,
                    "amplitude": a.amplitude,
                }
                for a in floor
            ]
            for floor in cal.floors
        ],
    }


def calibration_from_json(d: dict) -> GroundTruthCalibration:
    return GroundTruthCalibration(
        n_ring=int(d["n_ring"]),
        floors=tuple(
            tuple(
                AxisCalibration(
                    q_in=np.asarray(a["q_in"], dtype=float),
                    q_out=np.asarray(a["q_out"], dtype=float),
                    projection=np.asarray(a["projection"], dtype=float),
                    std=float(a["std"]),
                    amplitude=float(a["amplitude"]),
                )
                for a in floor
            )
            for floor in d["floors"]
        ),
    )


def _axis_active(
    scenario_spec: dict,
    floor_index: int,
    axis_index: int,
    environment: int,
) -> bool:
    if bool(scenario_spec["active_axes"][floor_index - 1][axis_index - 1]):
        return True
    for f, a, active_envs in scenario_spec.get("contextual_axes", []):
        if int(f) == floor_index and int(a) == axis_index:
            return int(environment) in {int(e) for e in active_envs}
    return False


def make_target(
    floors: Sequence[np.ndarray],
    environment: int,
    calibration: GroundTruthCalibration,
    scenario_spec: dict,
    seed: int,
    noise_sigma: float,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x0, f1, f2 = floors[:3]
    y = 0.42 * x0 + 0.23 * np.roll(x0, 1, axis=1) - 0.11 * np.roll(x0, -1, axis=1)
    for floor_index, (floor_data, axes) in enumerate(
        zip((f1, f2), calibration.floors), start=1
    ):
        base = x0 if floor_index == 1 else np.column_stack([x0, f1])
        for axis_index, axis in enumerate(axes, start=1):
            if not _axis_active(scenario_spec, floor_index, axis_index, environment):
                continue
            raw = floor_data @ axis.q_in
            coordinate = apply_projection_residual(base, raw, axis.projection) / axis.std
            y += axis.amplitude * coordinate[:, None] * axis.q_out[None, :]
    y += float(noise_sigma) * rng.normal(size=y.shape)
    return y


@dataclass
class EnvironmentData:
    floors: List[np.ndarray]
    target: np.ndarray


def build_environment_bundle(
    seed: int,
    calibration: GroundTruthCalibration,
    scenario_spec: dict,
    samples_environment: int,
    max_floors: int,
    noise_sigma: float,
) -> Dict[int, EnvironmentData]:
    bundle: Dict[int, EnvironmentData] = {}
    for env in range(4):
        x0 = generate_base_ring(
            int(samples_environment), env, seed * 10 + 100 + env, calibration.n_ring
        )
        floors = build_floors(x0, int(max_floors))
        target = make_target(
            floors,
            env,
            calibration,
            scenario_spec,
            seed * 10 + 200 + env,
            noise_sigma,
        )
        bundle[env] = EnvironmentData(floors=floors, target=target)
    return bundle


def topology_destroyed_floor(previous_floor: np.ndarray) -> np.ndarray:
    n_ring = previous_floor.shape[1]
    rng = np.random.default_rng(911 + n_ring)
    perm = np.arange(n_ring)
    rng.shuffle(perm)
    inv = np.argsort(perm)
    return relational_lift(previous_floor[:, perm])[:, inv]


def spectral_signature(direction: np.ndarray, max_mode: int = 5) -> np.ndarray:
    """Resolution-independent low-frequency complex Fourier signature."""
    direction = np.asarray(direction, dtype=float)
    n = len(direction)
    coeff = np.fft.fft(direction) / np.sqrt(float(n))
    modes = coeff[1 : min(max_mode, n // 2) + 1]
    sig = np.concatenate([modes.real, modes.imag])
    return sig / (np.linalg.norm(sig) + 1e-15)
