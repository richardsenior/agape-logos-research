#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Agape Logos <https://www.agapelogos.pl>
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Import the pinned, user-supplied Silverbox archive without network access.

This publication adapter leaves the scientific loaders and models unchanged.
It restores measured arrays with the original preprocessing and reattaches
historical prediction tails. It never trains a model or predicts its tail.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "external_data" / "silverbox_manifest.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_relative(name: str) -> Path:
    path = Path(name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Invalid manifest path: {name}")
    return path


def array_info(array):
    import numpy as np
    return {
        "dtype": str(array.dtype),
        "shape": list(array.shape),
        "sha256": hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest(),
    }


def verify_arrays(path: Path, expected: dict) -> int:
    import numpy as np
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(expected):
            raise RuntimeError(f"Array names differ from the historical file: {path.name}")
        for key, signature in expected.items():
            if array_info(data[key]) != signature:
                raise RuntimeError(f"Historical array mismatch: {path.name}:{key}")
    return len(expected)


def load_original_benchmark_loader(path: Path):
    name = "_agape_silverbox_original_benchmark_loader"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the original Silverbox data loader")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def import_archive(archive: Path) -> dict:
    import numpy as np
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    archive = archive.expanduser().resolve(strict=True)
    if not archive.is_file():
        raise ValueError("The supplied archive is not a regular file")
    actual_sha = sha256(archive)
    if actual_sha != manifest["archive_sha256"]:
        raise ValueError(
            "Silverbox SHA-256 mismatch; no files were installed.\n"
            f"Expected: {manifest['archive_sha256']}\nActual:   {actual_sha}\n"
            "Use the original SilverboxFiles.zip linked from the official benchmark page."
        )
    reference = ROOT / safe_relative(manifest["prediction_reference_file"])
    if sha256(reference) != manifest["prediction_reference_sha256"]:
        raise ValueError("The independent historical prediction reference has changed")
    required = manifest["required_local_files"]
    for row in required:
        safe_relative(row["path"])

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        env.setdefault(variable, "1")

    # Stage everything first: a bad input or preprocessing failure must not
    # leave partially restored benchmark inputs in the working project.
    with tempfile.TemporaryDirectory(prefix="agape_silverbox_import_") as temporary:
        stage = Path(temporary)
        for version in ("benchmark04", "floor08a"):
            destination = stage / "source" / version
            shutil.copytree(
                ROOT / "source" / version,
                destination,
                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "extracted"),
            )
            raw = destination / "data" / "raw"
            raw.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(archive, raw / "SilverboxFiles.zip")

        floor = stage / "source" / "floor08a"
        prepared = subprocess.run(
            [sys.executable, "PREPARE_DATA.py"], cwd=floor, env=env,
            capture_output=True, text=True, timeout=180,
        )
        if prepared.returncode:
            raise RuntimeError(
                "Original FLOOR0.8A PREPARE_DATA.py failed; nothing was installed.\n"
                + prepared.stderr[-4000:]
            )

        benchmark = stage / "source" / "benchmark04"
        loader = load_original_benchmark_loader(benchmark / "src" / "benchmark_data.py")
        _, tests = loader.silverbox_official()
        with np.load(reference, allow_pickle=False) as saved:
            expected_keys = {row["reference_key"] for row in manifest["prediction_records"]}
            if set(saved.files) != expected_keys:
                raise RuntimeError("Historical prediction reference has unexpected arrays")
            for record in manifest["prediction_records"]:
                series = tests[record["split"]]
                n_init = record["initialization"]
                if series.initialization != n_init or len(series.y) != record["samples"]:
                    raise RuntimeError("Original loader returned a different historical split")
                tail = saved[record["reference_key"]]
                if array_info(tail) != record["reference_array"]:
                    raise RuntimeError("Historical prediction tail integrity failure")

                # The first n_init values were observations transformed to
                # the model gauge and back. Reconstruct only that allowed
                # initialization; ALL forecast samples come from the old run.
                model = json.loads((ROOT / safe_relative(record["model_path"])).read_text())
                prefix = ((series.y[:n_init] - model["y_mean"]) / model["y_std"])
                prefix = prefix * model["y_std"] + model["y_mean"]
                y_pred = np.concatenate((prefix, tail))
                destination = stage / safe_relative(record["path"])
                destination.parent.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(
                    destination, u=series.u, y_true=series.y,
                    y_pred=y_pred, initialization=np.asarray(n_init, dtype=np.int64),
                )

        arrays_verified = 0
        file_checks = []
        for row in required:
            staged = stage / safe_relative(row["path"])
            if "arrays" in row:
                arrays_verified += verify_arrays(staged, row["arrays"])
            elif sha256(staged) != row["original_sha256"]:
                raise RuntimeError(f"Raw archive integrity failure: {row['path']}")
            file_checks.append({
                "path": row["path"],
                "numeric_identity_verified": "arrays" in row,
                "byte_identical_to_original": sha256(staged) == row["original_sha256"],
            })

        # Install only the 17 declared local inputs, leaving models, source
        # code and unrelated benchmark files as shipped.
        for row in required:
            relative = safe_relative(row["path"])
            destination = ROOT / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
                temporary_destination = Path(stream.name)
            try:
                shutil.copyfile(stage / relative, temporary_destination)
                os.replace(temporary_destination, destination)
            finally:
                temporary_destination.unlink(missing_ok=True)

    receipt = {
        "status": "imported_and_verified",
        "silverbox_archive_sha256": actual_sha,
        "restored_files": len(required),
        "verified_arrays": arrays_verified,
        "prediction_reference": "historical model outputs after initialization",
        "training_or_forecast_simulation_performed": False,
        "scientific_replay_performed": False,
        "next_command": "python run_checks.py",
        "files": file_checks,
    }
    (ROOT / "external_data" / "import_status.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--silverbox-archive", type=Path, required=True,
        help="Local original SilverboxFiles.zip; downloaded manually from the official source",
    )
    args = parser.parse_args()
    try:
        receipt = import_archive(args.silverbox_archive)
    except Exception as error:
        print(f"Import failed / Import nieudany: {error}", file=sys.stderr)
        return 2
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
