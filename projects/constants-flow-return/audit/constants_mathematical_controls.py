"""Small mathematical controls; does not rerun the complete v0.25B/v0.26A gates."""
from __future__ import annotations

import ast
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
PKG26 = ROOT / 'source/genesis26a'
PKG25 = ROOT / 'source/pointed25b'
spec = importlib.util.spec_from_file_location('audited_mrk_v026a', PKG26 / 'src/mrk_v026a.py')
m26 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m26
spec.loader.exec_module(m26)
sys.path.insert(0, str(PKG25))
from mrk_core.ring import Pair, cayley_step
from mrk_core.return_observer import ReturnObserver
from mrk_core.scale import TwoSlotLaw, enumerate_two_slot_laws, ratio_rows, select_minimal_law


def heis_mul(left, right):
    a, b, c = left
    x, y, z = right
    return ((a+x) % 2, (b+y) % 2, (c+z+a*y) % 2)


def heis_inverse(value):
    a, b, c = value
    return (a, b, (c+a*b) % 2)


def main():
    output = {'audit_date': '2026-11-15', 'scope': 'Targeted mathematical controls, no full gate replay.'}

    j = np.array([[0, -1], [1, 0]], dtype=int)
    initial = np.array([1, 0], dtype=int)
    final = np.linalg.matrix_power(j, 4) @ initial
    cert = m26.genesis_certificate(j)
    a, b = (1, 0, 0), (0, 1, 0)
    commutator = heis_mul(heis_mul(heis_mul(a, b), heis_inverse(a)), heis_inverse(b))
    output['orbit_vs_order_memory'] = {
        'v026a_certificate_passes_for_state_only_cycle': cert.passes,
        'distinct_orbit_states': cert.distinct_internal_states,
        'state_before': initial.tolist(),
        'state_after_full_cycle': final.tolist(),
        'max_future_readout_difference_32_continuations': int(max(np.max(np.abs(np.linalg.matrix_power(j, k) @ initial - np.linalg.matrix_power(j, k) @ final)) for k in range(32))),
        'commutator_J_and_inverse': (j @ np.linalg.matrix_power(j, 3) - np.linalg.matrix_power(j, 3) @ j).tolist(),
        'genuine_finite_order_memory_example': {
            'group': 'UT(3,F2)', 'A': a, 'B': b,
            'AB': heis_mul(a,b), 'BA': heis_mul(b,a),
            'commutator': commutator,
            'coarse_projection_of_commutator': commutator[:2],
            'commutator_squared': heis_mul(commutator, commutator),
            'interpretation': 'Nontrivial hidden bit and trivial coarse readout, with no chosen real flow or clock.'
        }
    }

    clock_rows = []
    h = 1.0 / 64
    for speed in [0.5, 1.0, 2.0]:
        observer = ReturnObserver(h)
        observer.update = cayley_step(speed*h)
        events = observer.run_until_closures(8)
        average_period = events[-1].position / len(events)
        ratios = ratio_rows(TwoSlotLaw(1,1),len(events),1,1)[-1]
        clock_rows.append({
            'speed': speed, 'step_in_reported_time': h,
            'closure_count': len(events), 'average_period': average_period,
            'half_period': average_period/2,
            'speed_times_half_period': speed*average_period/2,
            'scale_ratio_after_same_event_count': ratios['ratio'],
            'scale_pair': [ratios['current'],ratios['previous']],
            'steps': observer.steps,
        })
    n = 200000
    output['clock_and_normalization'] = {
        'v025b_clock_intervention': clock_rows,
        'scalar_flows_with_same_composition_law': [
            {'rate': rate, 'finite_compound_n': n, 'value': (1+rate/n)**n, 'analytic_limit': math.exp(rate)}
            for rate in [0.5,1.0,2.0]
        ],
        'interpretation': 'Timing changes the duration; the event-count-driven LIFT is identical at the same number of events.'
    }

    candidates = enumerate_two_slot_laws(8)
    legal = [law for law in candidates if law.legal_base()]
    coverage = [law for law in candidates if law.atomic() and law.covers_sources()]
    selected = select_minimal_law(candidates)
    relaxed = min(coverage,key=lambda law: (law.excess_copies(),law.synthesis_mass(),law.description_bits(),law.a,law.b))
    duplicated = TwoSlotLaw(1,2)
    exact_count = 0
    for current in range(1,6):
        for previous in range(1,6):
            forward = duplicated.step(current,previous)
            recovered = duplicated.inverse_step(*forward)
            exact_count += recovered == (current,previous)
    image = duplicated.step(5,3)
    output['lift_axioms_and_readback'] = {
        'candidate_count': len(candidates),
        'legal_with_unimodular_readback': len(legal),
        'legal_without_unimodularity': len(coverage),
        'selected_original': [selected.a,selected.b],
        'selected_without_unimodularity_same_minimum_cost': [relaxed.a,relaxed.b],
        'det_minus_two_example': {
            'law': [1,2], 'input': [5,3], 'forward': image,
            'inverse_of_forward': [str(x) for x in duplicated.inverse_step(*image)],
            'reachable_inputs_checked': 25, 'exact_recoveries': exact_count,
            'unreachable_integer_target': [10,5],
            'inverse_of_unreachable_target': [str(x) for x in duplicated.inverse_step(10,5)],
            'interpretation': 'Injective and exactly invertible on its image; not an automorphism of the entire integer lattice.'
        },
        'legal_growth_factors_without_minimality': [
            {'a': value, 'b': 1, 'rho': (value+math.sqrt(value*value+4))/2}
            for value in [1,2,3,4]
        ]
    }

    a3 = np.array([[0,-1],[1,-1]],dtype=int)
    metric = np.array([[2,-1],[-1,2]],dtype=int)
    output['geometry_assumptions'] = {
        'orientation_candidates_v026a': [a.tolist() for a in m26.search_minimal_orientation_generators()],
        'order_three_integer_map': a3.tolist(),
        'positive_metric': metric.tolist(),
        'third_power': np.linalg.matrix_power(a3,3).tolist(),
        'metric_invariance_error': int(np.max(np.abs(a3.T@metric@a3-metric))),
        'euclidean_metric_error': int(np.max(np.abs(a3.T@a3-np.eye(2,dtype=int)))),
        'genesis_certificate_passes': m26.genesis_certificate(a3).passes,
        'determinant_of_exp_A3_at_time_1': float(np.linalg.det(m26.matrix_exp_series(a3))),
        'analytic_determinant_exp_minus_1': math.exp(-1),
        'interpretation': 'A finite discrete return need not yield a periodic flow when the same matrix is used as an infinitesimal generator.'
    }

    pair_values = [Pair(1,2),Pair(3,-5),Pair(-2,4),Pair(0,1)]
    output['v025b_ring_is_commutative'] = {
        'pairs_checked': len(pair_values)**2,
        'max_commutator_norm': max((a*b).distance(b*a) for a in pair_values for b in pair_values),
        'algebraic_reason': '(x+yJ)(u+vJ)=(xu-yv)+(xv+yu)J; real coefficients commute.'
    }

    tree=ast.parse((PKG26/'src/mrk_v026a.py').read_text())
    names={'emerge_e_compound','emerge_e_series','emerge_pi_from_closure','search_minimal_projective_memory','emerge_phi_ratio'}
    output['v026a_constant_function_direct_calls']={
        node.name: sorted({call.func.id for call in ast.walk(node) if isinstance(call,ast.Call) and isinstance(call.func,ast.Name)})
        for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names
    }

    target=ROOT/'verification/constants_mathematical_controls.json'
    target.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(output,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
