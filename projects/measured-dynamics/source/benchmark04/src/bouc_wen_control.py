from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .benchmark_data import Series


def stationary_input(n: int, dt: float, seed: int) -> np.ndarray:
    """Band-limited stationary forcing; same law, independent seeds."""
    rng = np.random.default_rng(seed)
    white = rng.normal(size=n)
    u = np.zeros(n)
    for i in range(2, n):
        u[i] = 1.985 * u[i - 1] - 0.986 * u[i - 2] + 0.015 * white[i]
    u -= np.mean(u)
    u /= np.std(u) + 1e-12
    t = np.arange(n) * dt
    u = 0.8 * u + 0.2 * np.sin(2 * np.pi * 0.17 * t + rng.uniform(0, 2 * np.pi))
    return u / (np.std(u) + 1e-12)


def generate_bouc_wen(n: int, dt: float, seed: int, noise_relative: float = 0.001) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Canonical local Bouc-Wen positive control, not the official MATLAB test set.

    xdot=v
    vdot=u-c*v-alpha*k*x-(1-alpha)*k*z
    zdot=A*v-beta*|v|*|z|^(n-1)*z-gamma*v*|z|^n
    """
    u = stationary_input(n, dt, seed)
    x = np.zeros(n)
    v = np.zeros(n)
    z = np.zeros(n)
    mass, damping, stiffness = 1.0, 0.12, 1.0
    alpha, A, beta, gamma, power = 0.12, 1.0, 0.70, 0.20, 2

    def derivative(state: np.ndarray, force: float) -> np.ndarray:
        xx, vv, zz = state
        return np.array(
            [
                vv,
                (force - damping * vv - alpha * stiffness * xx - (1 - alpha) * stiffness * zz) / mass,
                A * vv - beta * abs(vv) * (abs(zz) ** (power - 1)) * zz - gamma * vv * (abs(zz) ** power),
            ]
        )

    state = np.zeros(3)
    for i in range(1, n):
        f0, f1 = u[i - 1], u[i]
        k1 = derivative(state, f0)
        k2 = derivative(state + 0.5 * dt * k1, 0.5 * (f0 + f1))
        k3 = derivative(state + 0.5 * dt * k2, 0.5 * (f0 + f1))
        k4 = derivative(state + dt * k3, f1)
        state = state + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        x[i], v[i], z[i] = state

    rng = np.random.default_rng(seed + 1000)
    y = x + rng.normal(scale=noise_relative * (np.std(x) + 1e-12), size=n)
    return u, y, z


def development_and_test() -> tuple[Series, Series, Series]:
    dt = 0.02
    u_train, y_train, _ = generate_bouc_wen(30000, dt, seed=31)
    u_val, y_val, _ = generate_bouc_wen(8000, dt, seed=47)
    u_test, y_test, _ = generate_bouc_wen(8000, dt, seed=59)
    return (
        Series("bouc_wen_control_train", u_train, y_train, dt, 50),
        Series("bouc_wen_control_validation", u_val, y_val, dt, 50),
        Series("bouc_wen_control_test", u_test, y_test, dt, 50),
    )
