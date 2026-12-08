#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mrk_hp_field_v0_35_optimized.py
==============================

MRK-core v0_34 (redukcja spektralna + auto-BC) + HP jako ciągłe pole tła (krajobraz obecny na każdym poziomie).

Co robi:
- buduje H_HP(start_a) jako "krajobraz DNA"
- uruchamia MRK-core baseline na samym H_HP
- uruchamia MRK-core z wpinaniem tła HP na KAŻDYM poziomie (przed auto-BC)
  i pokazuje jak zmienia się τ_total, pm oraz r.

Najważniejsze zasady (żeby nie popsuć rdzenia):
1) Wstrzyknięcie robimy PRZED auto-BC
2) Wstrzyknięcie robimy w bazie bieżącej przez projekcję U_total^T H_HP U_total
   (U_total powstaje z kolejnych U_low z redukcji spektralnej).
3) Po wstrzyknięciu auto-BC trzyma e_target i r_target => brak driftu energii.

Skrypt ma wbudowany cache (H_HP dla danego start_a), żeby testy były szybkie.

Uruchom:
  python mrk_hp_field_v0_35_optimized.py

Wypisze JSON i zapisze dwa CSV:
- hp_field_compare_examples_trimmed.csv
- hp_field_phase_sweep_12p4_to_12p5.csv
"""

from __future__ import annotations
import math, json, sys, importlib.util
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np


def import_from_path(mod_name: str, path: str):
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


core = import_from_path("mrk_core_v0_34", "mrk_core_v0_34_minimal_spectral.py")
hp   = import_from_path("hp_v7", "mini_hilbert_polya_v7_3planes.py")


# ---------- cache ----------
_HP_CACHE: Dict[Tuple, np.ndarray] = {}


def energy_scale_to_target(H: np.ndarray, target_e: float = 1.0) -> np.ndarray:
    W = core.sym(H.real)
    O = core.skew(H.imag)
    eTot = core.energy_densities(W, O)["eTot"]
    if eTot <= 0:
        return H
    return H * math.sqrt(target_e / eTot)


def build_hp_H_cached(
    start_a: int,
    *,
    K: int = 13,
    base: int = 12,
    layers_param: int = 1,
    window_mode: str = "log_wrap",
    win_alpha_mode: str = "phi_inv2",
    V_circ_mode: str = "none",
    A_circ_mode: str = "none",
    gamma0: float = 0.2,
    beta: float = 1.0,
    depth: Optional[int] = None,
    phase_mode: str = "deep",
    deep: int = 1,
    wrap_K: bool = True,
    normalize: str = "zscore",
    phase_j_mode: str = "flat",
    channels: Sequence[str] = ("bd3",),
    target_e: float = 1.0,
) -> np.ndarray:
    """
    Zwraca H (STRICT equilibrium) dla HP + normalizuje energię do target_e.
    """
    key = (int(start_a), K, base, layers_param, window_mode, win_alpha_mode,
           V_circ_mode, A_circ_mode, gamma0, beta, depth, phase_mode, deep,
           wrap_K, normalize, phase_j_mode, tuple(channels), float(target_e))
    if key in _HP_CACHE:
        return _HP_CACHE[key]

    if depth is None:
        depth = base

    L_window = base * layers_param + 1
    layers = hp.build_layers_S_cache(
        K=K, L_window=L_window, start_a=int(start_a),
        layers_param=layers_param, base=base,
        channels=channels, window_mode=window_mode,
        win_alpha_mode=win_alpha_mode,
    )
    D = layers[0].S.shape[0]

    A_blocks: List[np.ndarray] = []
    N_centers: List[float] = []
    for L in layers[:K]:
        M_k, _, _ = hp.block_normalize(L.S, L.evals, normalize)
        A_blocks.append(M_k.astype(complex))
        N_centers.append(0.5 * (L.a + L.b))

    V_raw = hp.build_V_fan_in(
        K, D,
        base=base, gamma0=gamma0, depth=int(depth),
        N_centers=N_centers, phase_mode=phase_mode, deep=deep,
        phase_j_mode=phase_j_mode,
        layers_param=layers_param,
        wrap_K=wrap_K,
    )

    V_use = hp.circulantize_blocks_k(V_raw, K=K, D=D) if (V_circ_mode == "project" and K > 1) else V_raw
    A_raw = hp.blockdiag(A_blocks, dtype=complex) + beta * V_use
    A_raw = (A_raw + A_raw.conjugate().T) / 2.0
    A_use = hp.circulantize_blocks_k(A_raw, K=K, D=D) if (A_circ_mode == "project" and K > 1) else A_raw
    A_use = (A_use + A_use.conjugate().T) / 2.0

    p = hp.make_J_permutation(K, D, flip_layers=True, flip_within=True)
    H = hp.build_H_equilibrium(A_use, p)
    H = energy_scale_to_target(H, target_e=target_e)

    _HP_CACHE[key] = H
    return H


# ---------- schedules ----------
_phi = 0.5 * (1.0 + math.sqrt(5.0))
_alpha = 1.0 / (_phi * _phi)


def _frac(x: float) -> float:
    return x - math.floor(x)


def start_a_schedule(start_a0: int, lv: int, *, base: int = 12, mode: str = "logwrap") -> int:
    """
    Jak wybierać start_a(lv) dla tła na kolejnych poziomach MRK.
    - static  : zawsze start_a0
    - logwrap : start_a0 * base^{frac(alpha*lv)}  (zmiana fragmentu w obrębie 1 dekady log-skali)
    - scale   : start_a0 * base^{lv}
    """
    a0 = int(start_a0)
    if mode == "static":
        return a0
    if mode == "logwrap":
        x = _frac(_alpha * lv)
        return max(2, int(round(a0 * (base ** x))))
    if mode == "scale":
        return max(2, int(round(a0 * (base ** lv))))
    raise ValueError("unknown schedule")


def make_tiny_state(n: int, *, seed: int = 42, scale: float = 1e-6) -> np.ndarray:
    rng = np.random.default_rng(seed)
    H = scale * (core.sym(rng.standard_normal((n, n))) + 1j * core.skew(rng.standard_normal((n, n))))
    # nie musimy normalizować — i tak na lv0 zrobimy auto-BC
    return H.astype(complex)


def baseline_hp_run(start_a: int, *, levels: int = 3, keep_frac: float = 0.8, min_keep: int = 16) -> "core.MRKRun":
    Hhp = build_hp_H_cached(start_a, target_e=1.0)
    return core.mrk_core_run(Hhp, np.eye(Hhp.shape[0]), levels=levels, keep_frac=keep_frac, min_keep=min_keep, Xi_seed=7, topdown=False)


def mrk_with_hp_field(
    start_a0: int,
    *,
    field_eps: float = 0.25,
    schedule: str = "logwrap",
    vacuum_mode: str = "from_total",  # from_total | fixed
    r_target_fixed: Optional[float] = None,
    levels: int = 3,
    keep_frac: float = 0.8,
    min_keep: int = 16,
    Xi_seed: int = 7,
) -> Dict[str, object]:
    """
    MRK-core, ale na każdym poziomie dodajemy tło HP do H przed auto-BC.

    vacuum_mode:
      - from_total: e_target,r_target bierzemy z H po wstrzyknięciu HP na lv=0 (i normalizacji eTot=1).
      - fixed     : e_target=1 oraz r_target=r_target_fixed (prawo próżni niezależne od start_a).
    """
    H0_full = build_hp_H_cached(start_a0, target_e=1.0)
    n0 = H0_full.shape[0]

    # stan początkowy (prawie pusty)
    H = make_tiny_state(n0)

    # mapa do bazy początkowej
    U_total = np.eye(n0)

    if vacuum_mode == "fixed":
        if r_target_fixed is None:
            raise ValueError("fixed requires r_target_fixed")
        e_target = 1.0
        r_target = float(r_target_fixed)
    elif vacuum_mode == "from_total":
        e_target = None
        r_target = None
    else:
        raise ValueError

    tau_total = 0.0
    devs: List[float] = []
    level_diags: List[Dict[str, object]] = []

    for lv in range(levels):
        n_in = H.shape[0]
        sa = start_a_schedule(int(start_a0), lv, base=12, mode=schedule)
        Hhp_full = build_hp_H_cached(sa, target_e=1.0)

        Hhp_proj = U_total.T @ Hhp_full @ U_total
        H = H + float(field_eps) * Hhp_proj

        if vacuum_mode == "from_total" and lv == 0:
            H = energy_scale_to_target(H, target_e=1.0)
            W0 = core.sym(H.real)
            O0 = core.skew(H.imag)
            ed0 = core.energy_densities(W0, O0)
            e_target = float(ed0["eTot"])
            r_target = float(ed0["r"])

        W = core.sym(H.real)
        O = core.skew(H.imag)
        Xi = core.make_Xi(n_in, seed=Xi_seed + lv)
        bc = core.auto_bc_balance(W, O, Xi, e_target=float(e_target), r_target=float(r_target))

        devs.append(abs(bc.diag["eTot"] - float(e_target)))
        tau_total += min(bc.diag["tau"], 1e11)

        Hb = bc.W + 1j * bc.O

        if n_in <= min_keep + 2:
            level_diags.append({
                "lv": lv, "n_in": n_in, "n_out": n_in, "start_a": sa,
                "pm": bc.diag["pm"], "tau": bc.diag["tau"], "r": bc.diag["r"],
                "sigma_v": bc.sigma_vac, "sigma_p": bc.sigma_pair, "z": bc.z, "reg": 0.0,
            })
            break

        sch = core.schur_reduce_spectral(Hb, bc.W, keep_frac=keep_frac, min_keep=min_keep)
        U_total = U_total @ sch.U_low
        H = sch.Heff

        level_diags.append({
            "lv": lv, "n_in": n_in, "n_out": H.shape[0], "start_a": sa,
            "pm": bc.diag["pm"], "tau": bc.diag["tau"], "r": bc.diag["r"],
            "sigma_v": bc.sigma_vac, "sigma_p": bc.sigma_pair, "z": bc.z, "reg": sch.reg,
        })

    return {
        "start_a0": int(start_a0),
        "schedule": schedule,
        "field_eps": float(field_eps),
        "e_target": float(e_target),
        "r_target": float(r_target),
        "tau_total": float(tau_total),
        "pm0": float(level_diags[0]["pm"]) if level_diags else float("nan"),
        "r0": float(level_diags[0]["r"]) if level_diags else float("nan"),
        "balance_dev": float(max(devs) if devs else 0.0),
        "sa_levels": [int(x["start_a"]) for x in level_diags],
        "levels": level_diags,
    }


def _summarize_core_run(run: "core.MRKRun") -> Dict[str, float]:
    lv0 = run.levels[0]
    return {
        "tau_total": float(run.tau_total),
        "pm0": float(lv0.pm),
        "tau0": float(lv0.tau),
        "r0": float(run.r0),
        "balance_dev": float(run.balance_max_abs_dev),
    }


def compare_examples() -> Dict[str, object]:
    """
    Porównanie baseline vs HP-field dla 3 start_a.
    """
    examples = [12**3, 12**3 + 1, 12**4]
    rows = []
    out = {"rows": []}

    for sa in examples:
        base = baseline_hp_run(sa)
        base_s = _summarize_core_run(base)

        fieldA = mrk_with_hp_field(sa, field_eps=0.25, schedule="logwrap", vacuum_mode="from_total", levels=3)
        fieldB = mrk_with_hp_field(sa, field_eps=0.25, schedule="logwrap", vacuum_mode="fixed", r_target_fixed=base.r0, levels=3)

        rows.append({
            "start_a": sa,
            "baseline_tau_total": base_s["tau_total"],
            "fieldA_tau_total": fieldA["tau_total"],
            "fieldB_tau_total": fieldB["tau_total"],
            "baseline_pm0": base_s["pm0"],
            "fieldA_pm0": fieldA["pm0"],
            "baseline_r0": base_s["r0"],
            "fieldA_r0": fieldA["r0"],
            "fieldA_sa_levels": fieldA["sa_levels"],
        })

        out["rows"].append({
            "start_a": sa,
            "baseline": base_s,
            "fieldA": fieldA,
            "fieldB": fieldB,
        })

    # zapis CSV (trimmed)
    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        df["fieldA_tau_ratio"] = df["fieldA_tau_total"] / df["baseline_tau_total"]
        df["fieldA_pm_diff"] = df["fieldA_pm0"] - df["baseline_pm0"]
        df.to_csv("hp_field_compare_examples_trimmed.csv", index=False)
    except Exception:
        pass

    return out


def phase_sweep_12p4_to_12p5() -> Dict[str, object]:
    """
    Sweep po fazie w zakresie [12^4, 12^5).
    5 punktów: x = 0, 0.25, 0.5, 0.75, 0.9  w start_a = 12^4 * 12^x
    """
    base = 12
    anchor = 12**4
    xs = [0.0, 0.25, 0.5, 0.75, 0.9]
    sas = [int(round(anchor * (base ** x))) for x in xs]

    rows = []
    for sa in sas:
        base_run = baseline_hp_run(sa)
        base_s = _summarize_core_run(base_run)
        field = mrk_with_hp_field(sa, field_eps=0.25, schedule="logwrap", vacuum_mode="from_total", levels=3)
        rows.append({
            "start_a": sa,
            "baseline_tau_total": base_s["tau_total"],
            "field_tau_total": field["tau_total"],
            "tau_ratio": field["tau_total"] / base_s["tau_total"],
            "baseline_r0": base_s["r0"],
            "field_r0": field["r0"],
            "baseline_pm0": base_s["pm0"],
            "field_pm0": field["pm0"],
            "field_sa_levels": field["sa_levels"],
        })

    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        df.to_csv("hp_field_phase_sweep_12p4_to_12p5.csv", index=False)
    except Exception:
        pass

    return {"rows": rows}


if __name__ == "__main__":
    out = {
        "compare_examples": compare_examples(),
        "phase_sweep_12p4_to_12p5": phase_sweep_12p4_to_12p5(),
        "hp_cache_size": len(_HP_CACHE),
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
