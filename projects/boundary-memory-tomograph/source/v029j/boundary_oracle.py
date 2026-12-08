#!/usr/bin/env python3
"""Boundary-only oracle for MRK v0.29J.

The evaluator may choose an arbitrary unit-norm probe, a scale and optionally a
single anonymous raw port to clamp.  It never receives hidden response matrices.
Noise is deterministic for a given query/replicate so the sealed run is fully
reproducible while repeated replicates remain statistically independent.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


class BoundaryOracle:
    def __init__(self, root: Path, relative_noise: float | None = None, noise_seed_offset: int = 0):
        self.root = Path(root)
        payload = np.load(self.root / "private" / "HIDDEN_BOUNDARY_RESPONSES.npz", allow_pickle=False)
        self._baseline = payload["baseline"]
        self._clamps = payload["clamps"]
        self.world_ids = [str(x) for x in payload["world_ids"]]
        self.index = {wid: i for i, wid in enumerate(self.world_ids)}
        self.noise_seed = int(payload["noise_seed"][0]) + int(noise_seed_offset)
        metadata = json.loads((self.root / "data" / "PUBLIC_METADATA.json").read_text(encoding="utf-8"))
        self.port_count = int(metadata["port_count"])
        self.scale_count = int(metadata["scale_count"])
        self.horizon = int(metadata["impulse_horizon"])
        self.relative_noise = float(metadata["main_relative_noise"] if relative_noise is None else relative_noise)
        self.query_budget = int(metadata["query_budget_per_world"])
        self.query_count = 0
        self.per_world_count = {wid: 0 for wid in self.world_ids}

    @staticmethod
    def _canonical_probe(probe: np.ndarray) -> np.ndarray:
        u = np.asarray(probe, dtype=float).reshape(-1)
        norm = float(np.linalg.norm(u))
        if norm <= 1.0e-15:
            raise ValueError("Probe must be nonzero")
        return u / norm

    def _noise_rng(
        self,
        world_id: str,
        scale: int,
        clamp_port: int | None,
        probe: np.ndarray,
        replicate: int,
    ) -> np.random.Generator:
        quantised = np.round(probe, 12).astype("<f8").tobytes()
        payload = (
            str(self.noise_seed).encode()
            + world_id.encode()
            + str(scale).encode()
            + str(clamp_port).encode()
            + str(replicate).encode()
            + quantised
        )
        seed = int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")
        return np.random.default_rng(seed)

    def impulse(
        self,
        world_id: str,
        scale: int,
        probe: np.ndarray,
        clamp_port: int | None = None,
        replicate: int = 0,
    ) -> np.ndarray:
        if world_id not in self.index:
            raise KeyError(f"Unknown world {world_id}")
        if not 1 <= int(scale) <= self.scale_count:
            raise ValueError(f"scale must be in 1..{self.scale_count}")
        if clamp_port is not None and not 0 <= int(clamp_port) < self.port_count:
            raise ValueError("Invalid clamp port")
        u = self._canonical_probe(probe)
        if len(u) != self.port_count:
            raise ValueError("Probe dimension mismatch")
        if self.per_world_count[world_id] >= self.query_budget:
            raise RuntimeError(f"Query budget exceeded for {world_id}")
        self.query_count += 1
        self.per_world_count[world_id] += 1
        i = self.index[world_id]
        if clamp_port is None:
            markov = self._baseline[i, int(scale) - 1]
        else:
            markov = self._clamps[i, int(clamp_port), int(scale) - 1]
        y = np.einsum("tij,j->ti", markov, u)
        if self.relative_noise > 0.0:
            rms = max(float(np.linalg.norm(y) / np.sqrt(y.size)), 1.0e-12)
            rng = self._noise_rng(world_id, int(scale), clamp_port, u, int(replicate))
            y = y + rng.normal(scale=self.relative_noise * rms, size=y.shape)
        return y

    def reset_counts(self) -> None:
        self.query_count = 0
        self.per_world_count = {wid: 0 for wid in self.world_ids}

    def public_state(self) -> dict[str, Any]:
        return {
            "world_count": len(self.world_ids),
            "port_count": self.port_count,
            "scale_count": self.scale_count,
            "relative_noise": self.relative_noise,
            "query_count": self.query_count,
            "per_world_count": dict(self.per_world_count),
        }
