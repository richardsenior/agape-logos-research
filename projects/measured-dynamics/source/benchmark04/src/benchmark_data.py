from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
EXTRACTED = ROOT / "data" / "extracted"


@dataclass(frozen=True)
class Series:
    name: str
    u: np.ndarray
    y: np.ndarray
    sampling_time: float
    initialization: int = 50


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_extracted() -> None:
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    jobs = {
        RAW / "SilverboxFiles.zip": EXTRACTED / "silverbox",
        RAW / "CascadedTanksFiles.zip": EXTRACTED / "cascaded_tanks",
    }
    for archive, target in jobs.items():
        marker = target / ".extracted_ok"
        if marker.exists():
            continue
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(target)
        marker.write_text(sha256(archive) + "\n", encoding="utf-8")


def source_manifest() -> dict:
    return {
        "SilverboxFiles.zip": {
            "sha256": sha256(RAW / "SilverboxFiles.zip"),
            "bytes": (RAW / "SilverboxFiles.zip").stat().st_size,
            "source": "https://drive.google.com/file/d/17iS-6oBUUgrmiAcrZoG9S5sOaljZnDSy/view",
        },
        "CascadedTanksFiles.zip": {
            "sha256": sha256(RAW / "CascadedTanksFiles.zip"),
            "bytes": (RAW / "CascadedTanksFiles.zip").stat().st_size,
            "source": "https://drive.google.com/file/d/1HnQf_gu0g_UlggoBqy2s34l9YJiFdN01/view",
        },
    }


def _load_silver_all() -> tuple[np.ndarray, np.ndarray]:
    ensure_extracted()
    p = EXTRACTED / "silverbox" / "SilverboxFiles" / "SNLS80mV.mat"
    d = loadmat(p)
    return d["V1"].ravel().astype(float), d["V2"].ravel().astype(float)


def silverbox_official() -> tuple[Series, dict[str, Series]]:
    """Reproduce the official nonlinear_benchmarks split exactly.

    Official source indices (Python half-open):
    arrow full 100:40575, arrow no extrapolation first 32000,
    multisine 40650:127400, first 75% train_val and last 25% test.
    """
    u, y = _load_silver_all()
    arrow_u, arrow_y = u[100:40575], y[100:40575]
    mult_u, mult_y = u[40650:127400], y[40650:127400]
    split = int(len(mult_u) * 0.75)
    train_val = Series("silverbox_train_multisine", mult_u[:split], mult_y[:split], 1 / 610.35, 50)
    tests = {
        "silverbox_test_multisine": Series("silverbox_test_multisine", mult_u[split:], mult_y[split:], 1 / 610.35, 50),
        "silverbox_test_arrow_full": Series("silverbox_test_arrow_full", arrow_u, arrow_y, 1 / 610.35, 50),
        "silverbox_test_arrow_no_extrapolation": Series(
            "silverbox_test_arrow_no_extrapolation", arrow_u[:32000], arrow_y[:32000], 1 / 610.35, 50
        ),
    }
    return train_val, tests


def silverbox_development(train_fraction: float = 0.80) -> tuple[Series, Series]:
    train_val, _ = silverbox_official()
    s = int(len(train_val.u) * train_fraction)
    return (
        Series("silverbox_development_train", train_val.u[:s], train_val.y[:s], train_val.sampling_time, 50),
        Series("silverbox_development_validation", train_val.u[s:], train_val.y[s:], train_val.sampling_time, 50),
    )


def _load_tanks_all() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
    ensure_extracted()
    p = EXTRACTED / "cascaded_tanks" / "CascadedTanksFiles" / "dataBenchmark.mat"
    d = loadmat(p)
    return (
        d["uEst"].ravel().astype(float),
        d["yEst"].ravel().astype(float),
        d["uVal"].ravel().astype(float),
        d["yVal"].ravel().astype(float),
        float(d["Ts"].ravel()[0]),
    )


def cascaded_tanks_official() -> tuple[Series, Series]:
    u_est, y_est, u_val, y_val, ts = _load_tanks_all()
    return (
        Series("cascaded_tanks_train", u_est, y_est, ts, 50),
        Series("cascaded_tanks_test", u_val, y_val, ts, 50),
    )


def cascaded_tanks_development(train_fraction: float = 0.70) -> tuple[Series, Series]:
    train_val, _ = cascaded_tanks_official()
    s = int(len(train_val.u) * train_fraction)
    return (
        Series("cascaded_tanks_development_train", train_val.u[:s], train_val.y[:s], train_val.sampling_time, 50),
        Series("cascaded_tanks_development_validation", train_val.u[s:], train_val.y[s:], train_val.sampling_time, 50),
    )


def split_manifest() -> dict:
    sb_train, sb_tests = silverbox_official()
    ct_train, ct_test = cascaded_tanks_official()
    return {
        "silverbox": {
            "full_samples": 131072,
            "train_val_samples": len(sb_train.u),
            "test_multisine_samples": len(sb_tests["silverbox_test_multisine"].u),
            "test_arrow_full_samples": len(sb_tests["silverbox_test_arrow_full"].u),
            "test_arrow_no_extrapolation_samples": len(sb_tests["silverbox_test_arrow_no_extrapolation"].u),
            "state_initialization": 50,
            "sampling_time": sb_train.sampling_time,
        },
        "cascaded_tanks": {
            "train_val_samples": len(ct_train.u),
            "test_samples": len(ct_test.u),
            "state_initialization": 50,
            "sampling_time": ct_train.sampling_time,
        },
    }


def write_manifests() -> None:
    out = ROOT / "manifests"
    out.mkdir(exist_ok=True)
    (out / "source_manifest.json").write_text(json.dumps(source_manifest(), indent=2), encoding="utf-8")
    (out / "official_split_manifest.json").write_text(json.dumps(split_manifest(), indent=2), encoding="utf-8")


if __name__ == "__main__":
    ensure_extracted()
    write_manifests()
    print(json.dumps({"sources": source_manifest(), "splits": split_manifest()}, indent=2))
