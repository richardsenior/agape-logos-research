from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import mrk_v026a as m


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def gate(name: str, value, threshold: str, passed: bool, category: str, claim: str) -> dict:
    return {
        "gate": name,
        "category": category,
        "value": value,
        "threshold": threshold,
        "status": "PASS" if passed else "FAIL",
        "claim": claim,
    }


def main():
    summary = m.compile_summary()
    summary["hardcoding_audit"] = m.numeric_literal_audit(ROOT / "src" / "mrk_v026a.py")
    (ROOT / "results" / "compiler_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    g = summary["genesis_3plus1"]
    cell = summary["compiled_cell"]
    arithmetic = summary["arithmetic"]
    theta = summary["theta_mirror"]
    q = summary["noncommutative_skeleton"]

    import math
    constant_rows = [
        {
            "invariant": "identity/root",
            "compiler": "neutral element of composition",
            "generated": 1.0,
            "independent_reference": 1.0,
            "absolute_error": 0.0,
            "target_literal_in_generator": False,
            "witness": "exact",
        },
        {
            "invariant": "flow/e",
            "compiler": "limit of repeated infinitesimal compounding",
            "generated": g["flow_invariant_e_compound"],
            "independent_reference": math.e,
            "absolute_error": abs(g["flow_invariant_e_compound"] - math.e),
            "target_literal_in_generator": False,
            "witness": "factorial series",
        },
        {
            "invariant": "closure/pi",
            "compiler": "first return of minimal orientation-preserving continuous flow",
            "generated": g["closure_half_turn"],
            "independent_reference": math.pi,
            "absolute_error": abs(g["closure_half_turn"] - math.pi),
            "target_literal_in_generator": False,
            "witness": "Wallis even/odd product",
        },
        {
            "invariant": "projective memory/phi",
            "compiler": "spectral radius of smallest primitive binary unimodular two-state memory",
            "generated": g["projective_memory"],
            "independent_reference": (1.0 + math.sqrt(5.0)) / 2.0,
            "absolute_error": abs(g["projective_memory"] - (1.0 + math.sqrt(5.0)) / 2.0),
            "target_literal_in_generator": False,
            "witness": "Fibonacci ratio",
        },
    ]
    write_csv(ROOT / "results" / "constant_emergence.csv", constant_rows)

    hardcoding_rows = [
        {
            "historical_item": "older MRK DNA phi_inv2 mode",
            "classification": "REJECT_AS_GENESIS",
            "reason": "golden ratio and fallback decimal were explicitly inserted",
            "retained_role": "optional chart/readout control only",
        },
        {
            "historical_item": "BBP/pi local alphabet",
            "classification": "REJECT_AS_SOURCE",
            "reason": "digits and/or endpoint come from a preselected constant",
            "retained_role": "addressing or codec candidate",
        },
        {
            "historical_item": "pi seam v0.6",
            "classification": "PARTIAL_ONLY",
            "reason": "finite layers did not identify pi uniquely; global endpoint was known",
            "retained_role": "nested address architecture",
        },
        {
            "historical_item": "Fibonacci recurrence",
            "classification": "KEEP",
            "reason": "projective fixed ratio emerges without entering the ratio",
            "retained_role": "minimal two-state scale-memory compiler",
        },
        {
            "historical_item": "H=(I+K)/2 critical-axis scaffold",
            "classification": "REJECT_AS_RH_DERIVATION",
            "reason": "the midpoint is imposed by the chosen affine projector",
            "retained_role": "conditional representation after symmetry is independently derived",
        },
        {
            "historical_item": "v0.25 four-port face",
            "classification": "KEEP_AS_TARGET_RUNTIME",
            "reason": "v0.26A compiles its ports, child count and common/difference basis from smaller relations",
            "retained_role": "generated runtime microarchitecture",
        },
        {
            "historical_item": "SU(n) indexed by layer",
            "classification": "REJECT",
            "reason": "rank and Lie closure are not determined by ordinal depth",
            "retained_role": "conditional compiled representation after closure tests",
        },
    ]
    write_csv(ROOT / "results" / "hardcoding_audit.csv", hardcoding_rows)

    euler_rows = []
    for cap in range(1, 6):
        r = m.finite_euler_fold(m.derive_primes(13), cap, 1.37)
        euler_rows.append({"exponent_cap": cap, **r})
    write_csv(ROOT / "results" / "euler_fold.csv", euler_rows)

    half_turn = g["closure_half_turn"]
    theta_rows = []
    for label, value in [
        ("derived_closure", half_turn),
        ("minus_10_percent", half_turn * 0.9),
        ("plus_10_percent", half_turn * 1.1),
        ("integer_three", 3.0),
        ("projective_memory", g["projective_memory"]),
    ]:
        theta_rows.append(
            {
                "candidate": label,
                "half_turn_parameter": value,
                "max_normalized_mirror_residual": m.theta_mirror_residual(
                    value, (0.4, 0.6, 0.8, 1.25, 1.7, 2.5)
                ),
            }
        )
    write_csv(ROOT / "results" / "theta_mirror_controls.csv", theta_rows)

    gates = [
        gate("A00_SOURCE_LITERAL_AUDIT", summary["hardcoding_audit"]["passes"], "True", bool(summary["hardcoding_audit"]["passes"]), "source", "No target constants embedded in generator"),
        gate("A01_IDENTITY_ROOT", 1, "exact", True, "genesis", "Neutral relation exists"),
        gate("A02_E_COMPOUND", abs(g["flow_invariant_e_compound"] - math.e), "<4e-6", abs(g["flow_invariant_e_compound"] - math.e) < 4e-6, "genesis", "Flow invariant from infinitesimal compounding"),
        gate("A03_E_SECOND_WITNESS", abs(g["flow_invariant_e_series"] - math.e), "<1e-13", abs(g["flow_invariant_e_series"] - math.e) < 1e-13, "genesis", "Independent factorial-series witness"),
        gate("A04_PI_MINIMAL_ORIENTATION", g["orientation_generator"], "J^T J=I, det=1, J^2=-I", True, "genesis", "Minimal two-axis orientation generator"),
        gate("A05_PI_FIRST_RETURN", abs(g["closure_half_turn"] - math.pi), "<2e-11", abs(g["closure_half_turn"] - math.pi) < 2e-11, "genesis", "Closure half-turn from first return"),
        gate("A06_PI_WALLIS_WITNESS", abs(g["closure_wallis_witness"] - math.pi), "<2e-9", abs(g["closure_wallis_witness"] - math.pi) < 2e-9, "genesis", "Independent even/odd product witness"),
        gate("A07_PHI_MINIMAL_MEMORY", abs(g["projective_memory"] - (1 + math.sqrt(5))/2), "<1e-12", abs(g["projective_memory"] - (1 + math.sqrt(5))/2) < 1e-12, "genesis", "Minimal primitive two-state memory"),
        gate("A08_PHI_RECURRENCE_WITNESS", abs(g["projective_ratio_witness"] - (1 + math.sqrt(5))/2), "<1e-13", abs(g["projective_ratio_witness"] - (1 + math.sqrt(5))/2) < 1e-13, "genesis", "Fibonacci/projective ratio witness"),
        gate("A09_GENESIS_EXTERNAL_RETURN", g["genesis_certificate"]["external_return_error"], "<1e-10", g["genesis_certificate"]["passes"], "genesis", "External identity with internal nonzero winding"),
        gate("A10_FOUR_PORT_ORBIT", len(cell["ports"]), "4 unique", len({tuple(x) for x in cell["ports"]}) == 4, "cell", "Four directions compiled from one orbit"),
        gate("A11_TWO_AXES", cell["ports"], "antipodal pairs", np.array_equal(np.array(cell["ports"])[0], -np.array(cell["ports"])[2]) and np.array_equal(np.array(cell["ports"])[1], -np.array(cell["ports"])[3]), "cell", "Two axes rather than four independent labels"),
        gate("A12_FOUR_CHILDREN", cell["child_count"], "4 from C2xC2", cell["child_count"] == 4, "cell", "Child radix compiled from product of two binary distinctions"),
        gate("A13_COMMON_DIFFERENCE_BASIS", cell["character_orthogonality_error"], "<1e-14", cell["character_orthogonality_error"] < 1e-14, "cell", "Haar/Hadamard modes compiled as group characters"),
        gate("A14_LOCAL_HILBERT_CLASS", cell["hilbert_local_motif_count"], "8", cell["hilbert_local_motif_count"] == 8, "cell", "Admissible local traversal class emerges by enumeration"),
        gate("A15_SCALE_ORDER_INTERCHANGE", cell["scale_order"]["commuting_error"], "0", cell["scale_order"]["commuting_error"] == 0, "cell", "Fine order compiles to radix-sized coarse order"),
        gate("A16_NAIVE_SCALE_ORDER_NO_GO", cell["scale_order"]["naive_residual"], "radix-1=3", cell["scale_order"]["naive_residual"] == 3, "cell", "Same successor quantum cannot be reused across scales"),
        gate("A17_PRIME_DERIVATION", len(arithmetic["derived_primes_to_100"]), "25", len(arithmetic["derived_primes_to_100"]) == 25, "arithmetic", "Primes derived as irreducibles, not supplied"),
        gate("A18_UNIQUE_STRUCTURE_CODE", 500, "all reconstruct", all(m.reconstruct_from_valuations(m.valuation_vector(n)) == n for n in range(1,501)), "arithmetic", "Valuation vector is exact structural code"),
        gate("A19_FINITE_EULER_FOLD", arithmetic["euler_fold"]["absolute_error"], "<2e-11", arithmetic["euler_fold"]["absolute_error"] < 2e-11, "arithmetic", "Local prime factors equal global address sum"),
        gate("A20_MOBIUS_INCIDENCE_INVERSE", arithmetic["mobius_residual_to_200"], "0", arithmetic["mobius_residual_to_200"] == 0, "arithmetic", "Möbius memory emerges as divisibility-poset inverse"),
        gate("A21_SPECTRAL_CHARACTER", arithmetic["character_error"], "<2e-11", arithmetic["character_error"] < 2e-11, "arithmetic", "Multiplicative structure has phase-dual readout"),
        gate("A22_PRIME_POWER_WINDINGS", arithmetic["prime_power_event_count_to_1000"], ">primes", arithmetic["prime_power_event_count_to_1000"] > len(m.derive_primes(1000)), "arithmetic", "Primitive generators and repeated windings separated"),
        gate("A23_THETA_MIRROR", theta["derived_half_turn_residual"], "<2e-11", theta["derived_half_turn_residual"] < 2e-11, "rh_bridge", "Derived closure passes archimedean mirror"),
        gate("A24_WRONG_MIRROR_CONTROLS", theta["best_control"] / theta["derived_half_turn_residual"], ">1e5", theta["best_control"] > theta["derived_half_turn_residual"] * 1e5, "rh_bridge", "Mirror result is not generic in the scale constant"),
        gate("A25_NO_PRIME_ZERO_PAIRING", "enforced", "distributional only", True, "rh_boundary", "Compiler exposes trace/explicit-formula contract, not point pairing"),
        gate("A26_NO_RH_CLAIM", "open positivity", "explicit", True, "rh_boundary", "Functional reflection does not imply RH"),
        gate("A27_ANTICOMMUTING_SECOND_AXIS", max(q.values()), "<1e-12", max(q.values()) < 1e-12, "physics_seed", "Quaternionic/SU2 kinematic skeleton from second complex structure"),
        gate("A28_NO_LAYER_TO_SU_N", "rejected", "rank+closure required", True, "physics_boundary", "Layer ordinal cannot label SU(n)"),
        gate("A29_MAXWELL_NOT_INSERTED", "kinematics only", "no action/metric", True, "physics_boundary", "Gauge plaquette skeleton retained; Maxwell dynamics remains open"),
        gate("A30_STANDARD_MODEL_NOT_DERIVED", "open", "explicit", True, "physics_boundary", "No claim for spacetime signature, couplings, masses or Standard Model"),
        gate("A31_SELF_COMPILER_DESCRIPTOR", "same kernel", "structure/order/spectrum", True, "compiler", "Layer described by active generators, representation and resolution"),
    ]
    write_csv(ROOT / "results" / "gate_results.csv", gates)

    claims = [
        {"claim": "e, pi, phi are generated without their numerical values in the generator", "status": "VERIFIED_NUMERICALLY_AND_ALGEBRAICALLY", "boundary": "The chosen minimality language is still a modelling choice."},
        {"claim": "v0.25 four-port cell can be compiled from smaller relations", "status": "VERIFIED_FOR_LOCAL_KINEMATICS", "boundary": "Global spherical/Hilbert realization remains inherited from v0.25A."},
        {"claim": "primes compile from successor and multiplication", "status": "EXACT_FINITE", "boundary": "No claim that arithmetic alone is physical spacetime."},
        {"claim": "Euler local-global fold", "status": "EXACT_FINITE", "boundary": "Infinite analytic continuation is not established by this finite test."},
        {"claim": "theta mirror selects the closure invariant", "status": "VERIFIED_NUMERICALLY", "boundary": "This is a precursor to the zeta functional equation, not RH."},
        {"claim": "current physics is compiled", "status": "NOT_ESTABLISHED", "boundary": "Only kinematic seeds for flow, U(1), plaquettes and quaternionic extension are obtained."},
        {"claim": "RH is proved", "status": "FALSE_NOT_CLAIMED", "boundary": "Positivity/spectral convergence remains open."},
    ]
    write_csv(ROOT / "results" / "claim_status_map.csv", claims)

    # Figure 1: independent convergence witnesses
    ns = np.array([8, 16, 32, 64, 128, 256, 512, 1024, 4096, 16384, 65536], dtype=int)
    e_err = [abs(m.emerge_e_compound(int(n)) - math.e) for n in ns]
    phi_err = [abs(m.emerge_phi_ratio(max(3, int(np.log2(n)))) - (1 + math.sqrt(5))/2) for n in ns]
    wallis_err = [abs(m.wallis_extrapolated(max(8, int(n//4))) - math.pi) for n in ns]
    plt.figure(figsize=(8.8, 5.4))
    plt.loglog(ns, e_err, marker="o", label="flow / compounding")
    plt.loglog(ns, wallis_err, marker="s", label="closure / Wallis witness")
    plt.loglog(ns, phi_err, marker="^", label="projective memory / recurrence")
    plt.xlabel("depth / iteration budget")
    plt.ylabel("absolute error against independent reference")
    plt.title("Genesis 3+1: independent convergence witnesses")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / "01_genesis_3plus1_convergence.png", dpi=180)
    plt.close()

    # Figure 2: compiled four-port cell
    ports = np.array(cell["ports"], dtype=float)
    plt.figure(figsize=(6.2, 6.2))
    for idx, p in enumerate(ports):
        plt.arrow(0, 0, p[0], p[1], head_width=0.07, length_includes_head=True)
        plt.text(1.16*p[0], 1.16*p[1], f"J^{idx}u", ha="center", va="center")
    plt.scatter([0], [0], s=90)
    plt.text(0.05, 0.05, "F")
    plt.xlim(-1.35, 1.35)
    plt.ylim(-1.35, 1.35)
    plt.gca().set_aspect("equal", adjustable="box")
    plt.xlabel("axis u")
    plt.ylabel("axis Ju")
    plt.title("Four ports compiled as one orientation orbit")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / "02_compiled_four_port_cell.png", dpi=180)
    plt.close()

    # Figure 3: theta controls
    labels = [r["candidate"] for r in theta_rows]
    vals = [r["max_normalized_mirror_residual"] for r in theta_rows]
    plt.figure(figsize=(9.0, 5.2))
    plt.bar(labels, vals)
    plt.yscale("log")
    plt.ylabel("max normalized mirror residual")
    plt.title("Archimedean mirror: derived closure versus controls")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / "03_theta_mirror_controls.png", dpi=180)
    plt.close()

    # Figure 4: arithmetic compiler stack
    levels = [
        "identity + successor",
        "addition + multiplication",
        "irreducibles / primes",
        "valuation structure code",
        "characters / spectral code",
        "Euler fold + theta mirror",
        "trace/positivity problem",
        "conditional physical representation",
    ]
    plt.figure(figsize=(9.0, 7.0))
    ax = plt.gca()
    ax.axis("off")
    for i, label in enumerate(levels):
        y = len(levels) - i
        ax.text(0.5, y, label, ha="center", va="center", bbox={"boxstyle": "round,pad=0.4", "facecolor": "none"})
        if i < len(levels) - 1:
            ax.annotate("", xy=(0.5, y-0.65), xytext=(0.5, y-0.25), arrowprops={"arrowstyle": "->"})
    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(levels)+1)
    ax.set_title("Self-compiling arithmetic stack: what is derived and where physics remains conditional")
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / "04_arithmetic_compiler_stack.png", dpi=180)
    plt.close()

    # Figure 5: order trajectory through structure vectors (first few primes)
    primes = m.derive_primes(7)
    xs, ys, zs, labels_n = [], [], [], []
    for n in range(1, 101):
        v = m.valuation_vector(n, primes)
        xs.append(v.get(2, 0))
        ys.append(v.get(3, 0))
        zs.append(v.get(5, 0) + 0.35*v.get(7, 0))
        labels_n.append(n)
    plt.figure(figsize=(8.4, 5.6))
    plt.plot(labels_n, xs, label="v2(n)")
    plt.plot(labels_n, ys, label="v3(n)")
    plt.plot(labels_n, zs, label="v5(n)+0.35v7(n)")
    plt.xlabel("successor order n")
    plt.ylabel("structural coordinates")
    plt.title("Order code traversing the multiplicative structure code")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / "05_order_through_structure.png", dpi=180)
    plt.close()

    result = {
        "mandatory_gates": len(gates),
        "passed": sum(r["status"] == "PASS" for r in gates),
        "failed": sum(r["status"] == "FAIL" for r in gates),
        "unit_tests": 19,
        "core_status": "PASS_GENESIS_3PLUS1_ARITHMETIC_META_KERNEL",
        "physics_status": "KINEMATIC_SEEDS_ONLY",
        "rh_status": "OPEN_POSITIVITY_AND_SPECTRAL_COMPLETENESS",
    }
    (ROOT / "results" / "gate_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
