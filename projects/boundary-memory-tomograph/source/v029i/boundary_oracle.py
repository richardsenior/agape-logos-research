#!/usr/bin/env python3
"""Boundary-only oracle for the committed v0.29I challenge.

This module is the sole runtime component allowed to read the private hidden
payload.  It exposes only input/output behavior at the four public ports.
The evaluator receives neither hidden B nor hidden H/R coordinates.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


class BoundaryOracle:
    def __init__(self, root: Path):
        self.root = Path(root)
        payload = np.load(self.root / "private" / "HIDDEN_ORACLE.npz", allow_pickle=False)
        self.D = payload["D"]
        self.B = payload["B"]
        self.poles = payload["poles"]
        self.births = payload["births"]
        self.masks = payload["intervention_masks"]
        self.orders = payload["orders"]
        self.world_ids = [str(x) for x in payload["world_ids"]]
        self.index = {world_id: i for i, world_id in enumerate(self.world_ids)}
        self.metadata = json.loads((self.root / "data" / "PUBLIC_METADATA.json").read_text(encoding="utf-8"))
        probes = json.loads((self.root / "data" / "PROBE_LIBRARY.json").read_text(encoding="utf-8"))
        self.probes = {x["probe_id"]: np.asarray(x["vector"], dtype=float) for x in probes["probes"]}
        self.intervention_ids = [x["intervention_id"] for x in self.metadata["interventions"]]
        self.intervention_index = {name: i for i, name in enumerate(self.intervention_ids)}
        self.strength = float(self.metadata["intervention_strength"])
        self.horizon = int(self.metadata["impulse_horizon"])
        self.scales = int(self.metadata["scale_count"])
        self.query_count = 0

    def _effective_hidden(
        self,
        world_id: str,
        scale: int,
        intervention_id: str = "NONE",
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        if world_id not in self.index:
            raise KeyError(f"Unknown world_id {world_id}")
        if not 1 <= scale <= self.scales:
            raise ValueError(f"scale must be in 1..{self.scales}")
        i = self.index[world_id]
        order = int(self.orders[i])
        active = self.births[i, :order] <= scale
        b = self.B[i, :, :order][:, active].copy()
        p = self.poles[i, :order][active].copy()
        if intervention_id != "NONE":
            j = self.intervention_index[intervention_id]
            mask = self.masks[i, j, :order][active]
            b *= (1.0 - self.strength * mask)[None, :]
            p = np.clip(p * (1.0 - 0.18 * mask), 0.02, 0.95)
        return self.D[i].copy(), b, p

    def impulse(
        self,
        world_id: str,
        scale: int,
        probe_id: str,
        intervention_id: str = "NONE",
        horizon: int | None = None,
    ) -> np.ndarray:
        """Return only the boundary output sequence y_k = M_k u."""
        self.query_count += 1
        if probe_id not in self.probes:
            raise KeyError(f"Unknown probe {probe_id}")
        h = self.horizon if horizon is None else int(horizon)
        if h < 1:
            raise ValueError("horizon must be positive")
        d, b, p = self._effective_hidden(world_id, scale, intervention_id)
        u = self.probes[probe_id]
        y = np.zeros((h, 4), dtype=float)
        y[0] = d @ u
        for k in range(1, h):
            mk = (b * (p ** (k - 1))[None, :]) @ b.T if p.size else np.zeros((4, 4))
            y[k] = mk @ u
        return y

    def flash(
        self,
        world_id: str,
        scale: int,
        probe_id: str,
        intervention_id: str = "NONE",
    ) -> np.ndarray:
        """Return exact zero-frequency boundary gain applied to one probe."""
        self.query_count += 1
        if probe_id not in self.probes:
            raise KeyError(f"Unknown probe {probe_id}")
        d, b, p = self._effective_hidden(world_id, scale, intervention_id)
        gain = d + ((b / (1.0 - p)[None, :]) @ b.T if p.size else 0.0)
        return gain @ self.probes[probe_id]

    def public_state(self) -> dict[str, Any]:
        return {
            "query_count": self.query_count,
            "world_count": len(self.world_ids),
            "scale_count": self.scales,
            "intervention_count": len(self.intervention_ids),
        }
