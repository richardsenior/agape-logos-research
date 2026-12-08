#!/usr/bin/env python3
"""Human-readable proof that DNA is trajectory only and state is explicit."""
from __future__ import annotations

import json
from pathlib import Path

from src.explicit_state import read_json, validate_state_payload
from src.trajectory_dna import decode_codon, split_codons, validate_trajectory_dna

root = Path(__file__).resolve().parent
summary = json.loads((root / "results" / "summary.json").read_text(encoding="utf-8"))
metrics = summary["causal_certificate"]["metrics"]
audit = summary["blind_access_audit"]
gates = summary["causal_certificate"]["gates"]
dna = (root / "genomes" / "EXAMPLE_TRAJECTORY.dna").read_text(encoding="ascii").strip()
state = read_json(root / "genomes" / "EXAMPLE_TRAJECTORY_STATE.json")
model_state = read_json(root / "genomes" / "EXAMPLE_MODEL_STATE.json")
validate_trajectory_dna(dna)
validate_state_payload(state)
source = (root / "src" / "trajectory_dna.py").read_text(encoding="utf-8")
all_changes = all(decode_codon(codon)[0] != decode_codon(codon)[2] for codon in split_codons(dna))
locks = [
    ("Przyszłe wyjście nie było dostępne runtime'owi", audit["future_output_values_seen_after_each_checkpoint"] == 0),
    ("Katalog evaluation nie był obecny w blind workspace", not audit["evaluation_directory_present"]),
    ("Horyzont obejmuje więcej niż jedną trajektorię", metrics["median_trajectory_count"] >= 2),
    ("Model przechodzi bramkę 3 s", gates["H09B_01_MEDIAN_3S_NRMSE"]),
    ("Historia poprawia wynik względem ablacji", gates["H09B_06_HISTORY_CAUSALITY"]),
    ("Zamrożony stan jest gorszy od aktualizowanego", metrics["median_nrmse_3s"] < metrics["median_frozen_state_nrmse_3s"]),
    ("Brak historii jest wyraźnie gorszy", metrics["median_nrmse_3s"] < 0.2 * metrics["median_no_history_nrmse_3s"]),
    ("Energia pętli ma osobny certyfikat", gates["H09B_03_LOOP_ENERGY"]),
    ("Dwanaście jawnych portów pozostaje zgodne", gates["H09B_04_SOFT_PORT_IMPRINT"]),
    ("DNA trajektorii przechodzi certyfikat", gates["H09B_05_TRAJECTORY_DNA"]),
    ("Free-run nie eksploduje", gates["H09B_07_FINITE_FREE_RUN"]),
    ("Niepewność obejmuje wynik", gates["H09B_08_UNCERTAINTY_COVERAGE"]),
    ("Każdy kodon DNA oznacza zmianę twarzy", all_changes),
    ("DNA nie zawiera funkcji pełnego kontenera", "encode_full_genome" not in source and "decode_full_genome" not in source),
    ("DNA nie używa bajtowego szyfrowania", all(token not in source for token in ("base64", "struct.pack", "zlib.crc32", "MAGIC ="))),
    ("Współczynniki pętli są jawne w JSON", len(state["continuous_loop_imprint"]["coefficients"]) > 0),
    ("Pamięć jest jawna w JSON", len(state["history_state"]["values"]) > 0),
    ("Dwanaście portów jest jawnych w JSON", len(state["soft_ports"]) == 12),
    ("Macierze wyuczonego modelu są jawne", "transition_weights" in model_state["arrays"]),
    ("Pakiet jawnie nie deklaruje zewnętrznego benchmarku", "public Bouc-Wen/Silverbox" in summary["claim_boundary"]),
]
for index, (label, passed) in enumerate(locks, 1):
    print(f"{index:02d}. {'TAK' if passed else 'NIE'} — {label}")
if not all(passed for _label, passed in locks):
    raise SystemExit(1)
print(f"PASS_MINIMAL_CAUSAL_PROOF {len(locks)}/{len(locks)}")
