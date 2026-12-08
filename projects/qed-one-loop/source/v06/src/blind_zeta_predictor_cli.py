from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .common import load_json, write_json
from .external_zeta_holdout import HoldoutSpec, QuadratureSpec, audit_hook_context, run_blind_predictor


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    output = Path(args.output).resolve()
    evaluation_reads, network_attempts = audit_hook_context()
    runtime = load_json(root / "config" / "runtime_config.json")
    holdout = runtime["holdout"]
    spec = HoldoutSpec(
        track_count=int(holdout["track_count"]),
        layer_count=int(holdout["layer_count"]),
        training_layers=int(holdout["training_layers"]),
        scale_min=float(holdout["scale_min"]),
        scale_max=float(holdout["scale_max"]),
        seed=int(holdout["seed"]),
        quadrature=QuadratureSpec(*[int(value) for value in holdout["quadrature"]], 1.0),
    )
    freeze = load_json(root / "config" / "external_frame_freeze.json")
    prediction = run_blind_predictor(root, freeze, spec)
    prediction["evaluation_reads"] = len(evaluation_reads)
    prediction["network_attempts"] = len(network_attempts)
    write_json(output, prediction)
    write_json(
        output.with_name("external_zeta_blind_access_audit.json"),
        {
            "evaluation_reads": evaluation_reads,
            "network_attempts": network_attempts,
            "workspace_contains_evaluation_directory": (root / "evaluation").exists(),
            "workspace_root": str(root),
        },
    )


if __name__ == "__main__":
    main()
