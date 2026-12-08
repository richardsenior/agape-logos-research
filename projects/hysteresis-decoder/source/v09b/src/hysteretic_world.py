#!/usr/bin/env python3
"""Continuous history-dependent Bouc-Wen-like benchmark world.

The public benchmark uses commanded displacement ``u(t)`` and measured
restoring force ``y(t)``.  The hidden hysteretic state and cumulative damage
are kept only in the evaluator.  Loop area ``∮ y du`` is therefore an
independent energy-like witness available from public input/output data.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .io_utils import write_json


@dataclass(frozen=True, slots=True)
class BoucWenParameters:
    stiffness: float = 8.0
    elastic_fraction: float = 0.16
    evolution_gain: float = 1.0
    beta: float = 0.55
    gamma: float = 0.45
    exponent: float = 2.0
    viscous: float = 0.08
    stiffness_damage: float = 0.16
    evolution_damage: float = 0.08
    damage_energy_scale: float = 120.0
    asymmetry: float = 0.05
    measurement_noise_fraction: float = 0.008


@dataclass(frozen=True, slots=True)
class WorldProgram:
    duration: float = 170.0
    dt: float = 0.01
    seed: int = 0
    variant: int = 0
    train_fraction: float = 0.58


@dataclass(frozen=True, slots=True)
class WorldData:
    time: np.ndarray
    input_displacement: np.ndarray
    output_force: np.ndarray
    hidden_hysteresis: np.ndarray
    cumulative_work: np.ndarray
    phase: np.ndarray
    instantaneous_amplitude: np.ndarray
    instantaneous_frequency: np.ndarray
    parameters: BoucWenParameters
    program: WorldProgram


def _smooth_step(time: np.ndarray, center: float, width: float) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-(time - center) / width))


def generate_input(program: WorldProgram) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    time = np.arange(0.0, program.duration, program.dt, dtype=float)
    variant = float(program.variant)
    amplitude = (
        0.72
        + 0.18 * np.sin(2.0 * np.pi * time / (31.0 + 0.7 * variant) + 0.27 * variant)
        + 0.10 * np.sin(2.0 * np.pi * time / (11.7 + 0.2 * variant))
    )
    amplitude += (0.08 + 0.01 * variant) * _smooth_step(time, 68.0 + 2.0 * variant, 3.0)
    amplitude -= 0.05 * _smooth_step(time, 125.0 - variant, 2.5)
    amplitude = np.clip(amplitude, 0.38, 1.18)

    frequency = (
        0.62
        + 0.10 * np.sin(2.0 * np.pi * time / (43.0 - 0.6 * variant) + 0.5)
        + 0.05 * np.sin(2.0 * np.pi * time / (17.0 + 0.3 * variant))
    )
    frequency += (0.10 + 0.006 * variant) * _smooth_step(time, 100.0 + variant, 4.0)
    frequency = np.clip(frequency, 0.38, 1.05)

    phase = np.cumsum(2.0 * np.pi * frequency) * program.dt + 0.19 * variant
    center = 0.04 * np.sin(2.0 * np.pi * time / (70.0 + variant))
    displacement = center + amplitude * np.sin(phase) + 0.04 * amplitude * np.sin(3.0 * phase + 0.3)
    return time, displacement, phase, amplitude, frequency


def simulate_world(program: WorldProgram, parameters: BoucWenParameters) -> WorldData:
    time, displacement, phase, amplitude, frequency = generate_input(program)
    dt = program.dt
    velocity = np.gradient(displacement, dt)
    output = np.zeros_like(displacement)
    hidden = np.zeros_like(displacement)
    cumulative = np.zeros_like(displacement)
    z = 0.0
    work = 0.0
    for index in range(1, len(time)):
        stiffness = parameters.stiffness * (
            1.0 - parameters.stiffness_damage * np.tanh(work / parameters.damage_energy_scale)
        )
        evolution_gain = parameters.evolution_gain * (
            1.0 - parameters.evolution_damage * np.tanh(work / parameters.damage_energy_scale)
        )
        speed = float(velocity[index - 1])
        dz = (
            evolution_gain * speed
            - parameters.beta * abs(speed) * (abs(z) ** (parameters.exponent - 1.0)) * z
            - parameters.gamma * speed * (abs(z) ** parameters.exponent)
        )
        dz += parameters.asymmetry * abs(speed) * (1.0 - z * z) * np.sign(displacement[index - 1] + 1.0e-15)
        z = float(np.clip(z + dt * dz, -1.8, 1.8))
        force = stiffness * (
            parameters.elastic_fraction * displacement[index]
            + (1.0 - parameters.elastic_fraction) * z
        ) + parameters.viscous * velocity[index]
        output[index] = force
        hidden[index] = z
        work += abs(force * (displacement[index] - displacement[index - 1]))
        cumulative[index] = work

    rng = np.random.default_rng(program.seed + 1234)
    output_scale = float(np.std(output[1:]))
    output += parameters.measurement_noise_fraction * output_scale * rng.normal(size=len(output))
    output[0] = output[1]
    return WorldData(
        time=time,
        input_displacement=displacement,
        output_force=output,
        hidden_hysteresis=hidden,
        cumulative_work=cumulative,
        phase=phase,
        instantaneous_amplitude=amplitude,
        instantaneous_frequency=frequency,
        parameters=parameters,
        program=program,
    )


def parameters_for_variant(variant: int) -> BoucWenParameters:
    value = float(variant)
    return BoucWenParameters(
        stiffness=7.4 + 0.34 * value,
        elastic_fraction=0.13 + 0.012 * (variant % 4),
        beta=0.49 + 0.025 * value,
        gamma=0.39 + 0.018 * value,
        viscous=0.065 + 0.006 * value,
        stiffness_damage=0.11 + 0.018 * value,
        evolution_damage=0.055 + 0.010 * value,
        damage_energy_scale=105.0 + 9.0 * value,
        asymmetry=0.035 + 0.008 * (variant % 3),
        measurement_noise_fraction=0.006 + 0.0015 * value,
    )


def save_world(path: Path, world: WorldData, *, public: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "time": world.time,
        "input_displacement": world.input_displacement,
        "output_force": world.output_force,
        "dt": np.asarray([world.program.dt], dtype=float),
    }
    if not public:
        payload.update(
            {
                "hidden_hysteresis": world.hidden_hysteresis,
                "cumulative_work": world.cumulative_work,
                "phase": world.phase,
                "instantaneous_amplitude": world.instantaneous_amplitude,
                "instantaneous_frequency": world.instantaneous_frequency,
            }
        )
    np.savez_compressed(path, **payload)


def metadata(world: WorldData) -> dict[str, Any]:
    return {
        "program": asdict(world.program),
        "parameters": asdict(world.parameters),
        "sample_count": int(len(world.time)),
        "input_contract": "commanded displacement u(t)",
        "output_contract": "measured restoring force y(t)",
        "hidden_contract": "hysteretic state and cumulative damage withheld from blind runtime",
    }
