from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def load(name: str):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def main() -> int:
    summary = load("summary.json")
    vertex = load("full_one_loop_transverse_vertex_certificate.json")
    bridge = load("transverse_hodge_bridge_certificate.json")
    audit = load("external_zeta_blind_access_audit.json")
    evaluation = load("external_zeta_layer_holdout_evaluation.json")
    seal = load("external_zeta_prediction_seal.json")
    gates = list(csv.DictReader((RESULTS / "gate_matrix.csv").open(encoding="utf-8")))

    checks = [
        ("DNA nie zawiera współczynników celu", "0.000248678" not in (ROOT / "genomes" / "layers.json").read_text()),
        ("wykonano bezpośredni integral jednej pętli", vertex["quadrature"]["point_count"] == 38016),
        ("korekcyjny Ward jest domknięty", vertex["metrics"]["correction_ward_residual"] < 1e-8),
        ("pełny Ward jest domknięty", vertex["metrics"]["full_ward_residual"] < 1e-8),
        ("MOM zachowuje Z1=Z2", abs(vertex["momentum_subtraction"]["Z1_minus_Z2"]) < 1e-15),
        ("część poprzeczna naprawdę jest poprzeczna", vertex["metrics"]["transverse_residual"] < 1e-7),
        ("pełna baza ma osiem kierunków", bridge["full_lorentz_spinor_rank"] == 8),
        ("osiem tensorów rekonstruuje vertex", vertex["metrics"]["tensor_reconstruction_relative"] < 5e-5),
        ("wszystkie osiem współczynników jest aktywne w ogólnym gauge", min(item["abs"] for item in vertex["transverse_coefficients"]) > 1e-8),
        ("kontrola cechowania Feynmanowskiego przechodzi", vertex["gauge_specific_check"]["feynman_gauge_max_abs_tau4_tau5_tau7"] < 1e-10),
        ("regulator UV stabilizuje wynik", vertex["convergence"]["pv_last_step_relative"] < 0.02),
        ("kwadratura stabilizuje wynik", vertex["convergence"]["quadrature_last_step_relative"] < 0.02),
        ("ranga transferu między kotwicami wynosi siedem", bridge["directed_anchor_transfer_rank"] == 7),
        ("T1 nie przenosi między kotwicami", bridge["T1_offdiagonal_norm"] < 1e-12),
        ("T1 zmienia odpowiedź diagonalną", bridge["T1_diagonal_norm"] > 1.0),
        ("diagonalna odpowiedź plus transfer odzyskują rangę osiem", bridge["combined_diagonal_and_transfer_rank"] == 8),
        ("ranga transferu przeżywa zmianę chartu gamma", bridge["offdiagonal_rank_invariant_under_unitary_chart"]),
        ("ramy zamrożono przed targetami", load("external_zeta_hypothesis_freeze_record.json")["freeze_created_before_target_generation"]),
        ("blind workspace nie zawierał evaluation", not audit["workspace_contains_evaluation_directory"]),
        ("blind runtime nie odczytał targetów", audit["evaluation_reads"] == []),
        ("blind runtime nie użył sieci", audit["network_attempts"] == []),
        ("prediction seal istnieje", len(seal["seal_witness"]) == 64),
        ("wszystkie ramy ζ są pełnego rzędu", evaluation["hypothesis_tests"]["zeta_frames_are_lossless_at_each_layer"]),
        ("kumulacja bloków poprawia redundancję", evaluation["hypothesis_tests"]["cumulative_zeta_readback_improves_noise_robustness"]),
        ("ζ nie została sztucznie ogłoszona zwycięzcą", not evaluation["hypothesis_tests"]["zeta_beats_best_matched_control_by_10_percent"]),
        ("ζ nie pokonała natywnego Hodge’a", not evaluation["hypothesis_tests"]["zeta_beats_native_affine"]),
        ("kanoniczna kolejność zer nie jest top 5%", not evaluation["hypothesis_tests"]["canonical_zero_order_top_five_percent"]),
        ("proste utożsamienie 8 tensorów z 8 pamięciami odrzucono", bridge["hodge_residual_transfer_rank"] == 7),
        ("wszystkie 24 bramki runtime mają PASS", summary["runtime_gates"] == {"pass": 24, "total": 24}),
        ("cztery hipotezy negatywne pozostały FAIL", sum(row["status"] == "FAIL" for row in gates) == 4),
    ]

    print("RELATIONAL QED v0.6 — minimalny dowód przyczynowy")
    print("=" * 70)
    failures = 0
    for index, (description, passed) in enumerate(checks, start=1):
        print(f"{index:02d}. {'TAK' if passed else 'NIE'} — {description}")
        failures += 0 if passed else 1
    print("=" * 70)
    print(f"Wynik: {len(checks) - failures}/{len(checks)}")
    if failures:
        return 1
    print("Ważne: pozytywny runtime QED nie zmienia negatywnego wyniku testu ζ.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
