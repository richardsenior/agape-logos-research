#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hp_hp_helix12x12_parents_brightdark_sameStart_v0_01.py
=====================================================

Cel: przetestować dobór rodziców "ten sam start_a / anchor":
- Rodzic jasny (bright) i rodzic ciemny (dark) startują z tych samych okien (log-wrap flight),
- Dziecko (mechanizm) zostaje bez zmian: DTW -> typy kroków -> impulsy (switch bright<->dark),
- DNA = filtr obserwatora {A,C,G,T}->{1,i,-1,-i} (matched filter),
- Readout: helisa 12×12 (4 ćwiartki × 3 kordon) dla dwóch nitek (druga w +90°),
- K: wybór kK z SCORE = Power*IPR,
- L: wybór kL najbliższy 2*kK (bez dopasowywania).

Nowy dobór rodziców:
  Kanał A (Re):
    - bright = S_bright(t), dark = S_dark(t) z BD3 dla tego samego okna,
    - redukcja do fazy: z(t) = <S(t)·1, exp(i*phi_j)> / |...|
      gdzie phi_j = phase_for_j(j, mode="dir12_plane3").
    - DTW na S^1 (arccos(|dot|)) -> impulsy pA.

  Kanał B (Im):
    - bright = Q(t) z prymów (2,3), dark = Q(t) z prymów (5,7),
    - DTW na S^3 -> impulsy pB.

Walidacja (opcjonalnie):
  Jeśli w folderze są:
    - validation_xray_lines_anchor15_k1.csv (Ka1_eV dla Z=10..36)
    - validation_L_lines_anchor15_k1.csv (La1 dla Z=20..36)
  to policzy MAPE dla Kα1 i Lα1.

Wymaga w tym samym folderze:
  - mini_hilbert_polya_v7_3planes.py
  - kalpha_two_subject_clean_v0_38.py
  - hp_hp_twochild_complementary_v0_04.py
"""

from __future__ import annotations
import math
from pathlib import Path
from typing import Tuple, List

import numpy as np
import pandas as pd
import importlib.util
import sys


HERE = Path(__file__).resolve().parent

def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hp3 = load_module("hp3_bd_par", HERE / "mini_hilbert_polya_v7_3planes.py")
kalpha38 = load_module("kalpha38_bd_par", HERE / "kalpha_two_subject_clean_v0_38.py")
twochild = load_module("twochild_bd_par", HERE / "hp_hp_twochild_complementary_v0_04.py")

# --- helix readout helpers (skopiowane z hp_hp_helix12x12_predict_v0_01.py) ---
quarter_map = {"A": 0, "C": 1, "G": 2, "T": 3}

def resample_nearest(x: np.ndarray, L: int) -> np.ndarray:
    n = len(x)
    if n == L:
        return x.copy()
    idx = np.round(np.linspace(0, n - 1, L)).astype(int)
    return x[idx]

def active_three_in_quarter(dna_char: str, shift_quarters: int = 0) -> List[int]:
    q = (quarter_map.get(dna_char, 0) + shift_quarters) % 4
    return [q * 3 + r for r in (0, 1, 2)]

def build_X_12x12(dna: str, amp: np.ndarray, shift_quarters: int = 1) -> np.ndarray:
    L = len(amp)
    X = np.zeros((L, 12 * 12), dtype=complex)
    n = len(dna)
    for t in range(L):
        a = amp[t]
        if a == 0:
            continue
        ch = dna[t % n]
        I = active_three_in_quarter(ch, shift_quarters=0)
        J = active_three_in_quarter(ch, shift_quarters=shift_quarters)
        val = a / 9.0
        for i in I:
            base = i * 12
            for j in J:
                X[t, base + j] += val
    return X

def spectrum_power_and_ipr(X: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    F = np.fft.fft(X, axis=0)
    L = X.shape[0]
    H = L // 2 + 1
    Fh = F[:H, :]
    P = np.sum(np.abs(Fh) ** 2, axis=1)
    num = np.sum(np.abs(Fh) ** 4, axis=1)
    IPR = num / (P ** 2 + 1e-30)
    SCORE = P * IPR
    SCORE[0] = 0.0
    return P, IPR, SCORE

def pick_kK_kL_from_score(SCORE: np.ndarray, M_K: int = 4, M_L: int = 8) -> Tuple[int, int]:
    idx = np.argsort(SCORE)[::-1]
    idx = idx[idx > 0]
    topK = idx[:M_K]
    if topK.size == 0:
        return 0, 0
    kK = int(np.min(topK))

    topL = idx[:M_L]
    cand = topL[topL > kK]
    if cand.size == 0:
        kL = int(2 * kK)
    else:
        target = 2 * kK
        dist = np.abs(cand - target)
        kL = int(cand[np.argsort(dist)[0]])
    return kK, kL

def kK_kL_for_Z(Z: int, pA: np.ndarray, pB: np.ndarray, M_K: int = 4, M_L: int = 8) -> Tuple[int, int]:
    dna = kalpha38.dna_from_aufbau(int(Z), mode="electron")
    LA, LB = len(pA), len(pB)

    gA = twochild.template_from_dna(dna, LA)
    yA = twochild.matched_filter(pA, gA)
    gB = twochild.template_from_dna(dna, LB)
    yB = twochild.matched_filter(pB, gB)
    yB = resample_nearest(yB, LA)

    amp = yA + 1j * yB
    X = build_X_12x12(dna, amp, shift_quarters=1)
    _P, _IPR, SCORE = spectrum_power_and_ipr(X)
    return pick_kK_kL_from_score(SCORE, M_K=M_K, M_L=M_L)

# --- NOWE: rodzice bright/dark z tego samego anchor ---
def phase_series_from_bd3(anchor: int, T: int, window_len: int, base: int, alpha: float, layers: int = 3) -> Tuple[np.ndarray, np.ndarray]:
    """
    Zwraca dwa szeregi jednostkowe na S^1:
      zB[t] = faza z S_bright(t)
      zD[t] = faza z S_dark(t)

    Okna są te same co w twochild.log_wrap_windows(anchor,...)
    """
    windows = twochild.log_wrap_windows(anchor, T, window_len, base, alpha)
    starts = [a for a, _b in windows]
    # fazy kierunków w bazie
    D = layers * base + 1
    phis = np.array([hp3.phase_for_j(j, D, mode="dir12_plane3", base=base, layers=layers) for j in range(D)], dtype=float)
    exp_i_phi = np.exp(1j * phis)
    ones = np.ones(D, dtype=float)

    zB = np.zeros(T, dtype=complex)
    zD = np.zeros(T, dtype=complex)
    for t, a in enumerate(starts):
        Sb, Sd, _Sr = kalpha38.cached_bd3(int(a), window_len, layers, base)
        # projekcja na fazę: r = S*1, potem moment fazowy
        rB = Sb @ ones
        rD = Sd @ ones
        cB = np.dot(rB, exp_i_phi)
        cD = np.dot(rD, exp_i_phi)
        if abs(cB) < 1e-12:
            cB = 1 + 0j
        if abs(cD) < 1e-12:
            cD = 1 + 0j
        zB[t] = cB / abs(cB)
        zD[t] = cD / abs(cD)
    # embedding do R^2 unit vectors
    vB = np.stack([zB.real, zB.imag], axis=1)
    vD = np.stack([zD.real, zD.imag], axis=1)
    return vB, vD

def cost_matrix_S1(v1: np.ndarray, v2: np.ndarray) -> np.ndarray:
    dot = np.abs(v1 @ v2.T)
    dot = np.clip(dot, -1.0, 1.0)
    return np.arccos(dot)

def compute_pA_from_bd3_bright_dark(anchor: int, T: int, window_len: int, base: int, alpha: float, layers: int = 3) -> np.ndarray:
    vB, vD = phase_series_from_bd3(anchor, T, window_len, base, alpha, layers=layers)
    cost = cost_matrix_S1(vB, vD)
    _path, steps = twochild.dtw_path(cost)
    types = twochild.steps_to_types(steps)
    return twochild.event_signal_from_types(types)

def compute_pB_from_quat_bright_dark(anchor: int, T: int, window_len: int, base: int, alpha: float) -> np.ndarray:
    Qbright = twochild.subject_Q(anchor, T, window_len, base, alpha, primes_key="2,3")
    Qdark   = twochild.subject_Q(anchor, T, window_len, base, alpha, primes_key="5,7")
    cost = twochild.cost_matrix_Q(Qbright, Qdark)
    _path, steps = twochild.dtw_path(cost)
    types = twochild.steps_to_types(steps)
    return twochild.event_signal_from_types(types)


def main():
    anchor = 15
    base = 12
    T = 128
    window_len = 37
    layers = 3
    alpha = twochild.alpha_phi_inv2()

    # --- dzieci (impulsy) ---
    pA = compute_pA_from_bd3_bright_dark(anchor, T, window_len, base, alpha, layers=layers)
    pB = compute_pB_from_quat_bright_dark(anchor, T, window_len, base, alpha)

    # --- kK,kL dla Z ---
    rows = []
    for Z in range(10, 37):
        kK, kL = kK_kL_for_Z(Z, pA, pB, M_K=4, M_L=8)
        rows.append((Z, kK, kL))
    df = pd.DataFrame(rows, columns=["Z", "kK_brightdarkParents", "kL_brightdarkParents"])
    out_csv = HERE / "helix12x12_kK_kL_Z10_36_brightdarkParents_anchor15.csv"
    df.to_csv(out_csv, index=False)
    print(f"[ok] wrote {out_csv}")

    # --- opcjonalna walidacja ---
    valK_path = HERE / "validation_xray_lines_anchor15_k1.csv"
    if valK_path.exists():
        valK = pd.read_csv(valK_path)
        m = valK.merge(df, on="Z", how="left")
        Ka1_Cu = float(m.loc[m.Z == 29, "Ka1_eV"].iloc[0])
        kCu = int(m.loc[m.Z == 29, "kK_brightdarkParents"].iloc[0])
        m["Ka1_pred"] = Ka1_Cu * (kCu / m["kK_brightdarkParents"].astype(float)) ** 2
        m["Ka1_err_pct"] = 100.0 * (m["Ka1_pred"] - m["Ka1_eV"]) / m["Ka1_eV"]
        mape = float(np.mean(np.abs(m["Ka1_err_pct"])))
        print(f"[Ka1] MAPE = {mape:.3f}% (anchor={anchor})")

    valL_path = HERE / "validation_L_lines_anchor15_k1.csv"
    if valL_path.exists():
        valL = pd.read_csv(valL_path)
        m = valL.merge(df, on="Z", how="left")
        La1_Cu = float(m.loc[m.Z == 29, "La1"].iloc[0])
        kLCu = int(m.loc[m.Z == 29, "kL_brightdarkParents"].iloc[0])
        m["La1_pred"] = La1_Cu * (kLCu / m["kL_brightdarkParents"].astype(float)) ** 2
        m["La1_err_pct"] = 100.0 * (m["La1_pred"] - m["La1"]) / m["La1"]
        mape = float(np.mean(np.abs(m["La1_err_pct"])))
        print(f"[La1] MAPE = {mape:.3f}% (anchor={anchor})")


if __name__ == "__main__":
    main()
