from __future__ import annotations

from dataclasses import asdict, dataclass
import numpy as np

from .global_glue import learn_binary_count_rule
from .local_cell import LocalCellMemory, companion_from_trace, exact_polarization


@dataclass(frozen=True)
class ControlsResult:
    disjoint_union_rule: str
    disjoint_union_relation_birth: bool
    shuffled_holdout_relative_error: float
    shuffled_rejected: bool
    off_circle_trace: int
    off_circle_duality_defect: float
    off_circle_polarization_min_eigenvalue: float
    off_circle_rejected: bool
    chart_trials: int
    chart_passed: int
    chart_max_spectrum_error: float
    chart_max_metric_invariance_error: float
    all_controls_pass: bool

    def as_dict(self) -> dict:
        return asdict(self)


def run_controls(cells: list[LocalCellMemory], train_n: int, chart_trials: int, seed: int) -> ControlsResult:
    a, b = cells[0], cells[1]
    disjoint = [x + y for x, y in zip(a.counts, b.counts)]
    coeffs, _, disjoint_holdout = learn_binary_count_rule(a.counts, b.counts, disjoint, train_n)
    if coeffs == (0, 1, 1, 0):
        disjoint_rule = "DIRECT_SUM"
    else:
        disjoint_rule = "OTHER"
    disjoint_birth = coeffs == (0, 0, 0, 1)

    # A false global relation preserves the marginals but changes the pairing of
    # extension degrees after training. A frozen tensor law must fail holdout.
    rng = np.random.default_rng(seed)
    b_shuffled = list(b.counts)
    holdout = np.asarray(b_shuffled[train_n:], dtype=object)
    if len(holdout) > 1:
        holdout = np.roll(holdout, 1)
    false_global = [
        int(a.counts[i] * (b.counts[i] if i < train_n else holdout[i - train_n]))
        for i in range(len(a.counts))
    ]
    coeffs_false, _, false_holdout = learn_binary_count_rule(a.counts, b.counts, false_global, train_n)
    shuffled_rejected = false_holdout > 1e-3

    q = a.q
    bad_trace = int(np.floor(2 * np.sqrt(q))) + 1
    F_bad = companion_from_trace(bad_trace, q).astype(float)
    U_bad = F_bad / np.sqrt(q)
    G_bad = exact_polarization(bad_trace, q)
    roots_bad = np.linalg.eigvals(F_bad)
    duality_defect = float(abs(np.prod(roots_bad) - q) / q)
    min_eig_bad = float(np.min(np.linalg.eigvalsh(G_bad)))
    off_rejected = duality_defect < 1e-12 and min_eig_bad < 0

    chart_passed = 0
    max_spectrum_error = 0.0
    max_metric_error = 0.0
    for _ in range(chart_trials):
        S = rng.normal(size=(2, 2))
        while abs(np.linalg.det(S)) < 0.2:
            S = rng.normal(size=(2, 2))
        Sinv = np.linalg.inv(S)
        F = a.matrix_array()
        G = a.metric_array()
        Fc = S @ F @ Sinv
        Gc = Sinv.T @ G @ Sinv
        Uc = Fc / np.sqrt(q)
        spectrum_error = float(
            np.max(
                np.abs(
                    np.sort_complex(np.linalg.eigvals(Fc))
                    - np.sort_complex(np.linalg.eigvals(F))
                )
            )
        )
        metric_error = float(np.linalg.norm(Uc.T @ Gc @ Uc - Gc, ord=2))
        max_spectrum_error = max(max_spectrum_error, spectrum_error)
        max_metric_error = max(max_metric_error, metric_error)
        if spectrum_error < 1e-8 and metric_error < 1e-8 and np.min(np.linalg.eigvalsh(Gc)) > 0:
            chart_passed += 1

    all_pass = (
        disjoint_rule == "DIRECT_SUM"
        and not disjoint_birth
        and shuffled_rejected
        and off_rejected
        and chart_passed == chart_trials
    )
    return ControlsResult(
        disjoint_union_rule=disjoint_rule,
        disjoint_union_relation_birth=disjoint_birth,
        shuffled_holdout_relative_error=float(false_holdout),
        shuffled_rejected=bool(shuffled_rejected),
        off_circle_trace=bad_trace,
        off_circle_duality_defect=duality_defect,
        off_circle_polarization_min_eigenvalue=min_eig_bad,
        off_circle_rejected=bool(off_rejected),
        chart_trials=chart_trials,
        chart_passed=chart_passed,
        chart_max_spectrum_error=max_spectrum_error,
        chart_max_metric_invariance_error=max_metric_error,
        all_controls_pass=bool(all_pass),
    )
