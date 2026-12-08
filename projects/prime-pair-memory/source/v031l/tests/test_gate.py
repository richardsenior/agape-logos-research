from __future__ import annotations
import importlib.util, json, math
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('run_gate',ROOT/'run_gate.py')
rg=importlib.util.module_from_spec(spec); spec.loader.exec_module(rg)

def J(rel): return json.loads((ROOT/rel).read_text(encoding='utf-8'))

def test_honest_status(): assert J('results/FINAL_STATUS.json')['RH_PROVED'] is False

def test_version(): assert J('results/FINAL_STATUS.json')['version']=='v0.31L'

def test_topology_disk():
    t=J('results/TOPOLOGICAL_FILLING_SUMMARY.json')
    assert t['disk']['cycle_closed'] and t['disk']['cycle_fillable'] and t['disk']['betti_1']==0

def test_topology_circle_closed_not_filled():
    t=J('results/TOPOLOGICAL_FILLING_SUMMARY.json')
    assert t['circle']['cycle_closed'] and not t['circle']['cycle_fillable'] and t['circle']['betti_1']==1

def test_annulus_pair_fills():
    t=J('results/TOPOLOGICAL_FILLING_SUMMARY.json')['annulus']
    assert t['outer_closed'] and t['inner_closed']
    assert not t['outer_fillable'] and not t['inner_fillable']
    assert t['outer_minus_inner_fillable'] and t['band_boundary_equals_outer_minus_inner']

def test_boundary_squared_zero():
    t=J('results/TOPOLOGICAL_FILLING_SUMMARY.json')
    assert t['disk']['d1d2_zero'] and t['annulus']['d1d2_zero']

def test_gram_positive_diagnostic():
    d=np.load(ROOT/'data'/'SCREW_BOUNDARY_FILLING_DATA.npz')
    assert np.linalg.eigvalsh(d['gram'])[0]>0

def test_cholesky_reconstruction():
    d=np.load(ROOT/'data'/'SCREW_BOUNDARY_FILLING_DATA.npz')
    assert np.max(np.abs(d['cholesky']@d['cholesky'].T-d['gram']))<1e-12

def test_all_scalar_schur_residuals_positive():
    df=pd.read_csv(ROOT/'results'/'NESTED_FILLING_SWEEP.csv')
    assert np.all(df.schur_residual>0)

def test_cholesky_direct_limit_compatibility():
    df=pd.read_csv(ROOT/'results'/'NESTED_FILLING_SWEEP.csv')
    assert df.cholesky_compatibility_error.max()<1e-12

def test_logdet_telescope():
    df=pd.read_csv(ROOT/'results'/'NESTED_FILLING_SWEEP.csv')
    assert df.logdet_telescoping_error.max()<1e-10

def test_feature_gauge_raw_nontrivial():
    df=pd.read_csv(ROOT/'results'/'FEATURE_GAUGE_ALIGNMENT.csv')
    assert df.raw_feature_mismatch.max()>0.09

def test_feature_gauge_unitary_alignment():
    df=pd.read_csv(ROOT/'results'/'FEATURE_GAUGE_ALIGNMENT.csv')
    assert df.procrustes_aligned_mismatch.max()<1e-12

def test_pair_hadamard_split():
    df=pd.read_csv(ROOT/'results'/'TWIN_ANNULUS_SCHUR_SHELLS.csv')
    assert df.hadamard_offdiag_abs.max()<1e-12

def test_pair_channels_positive_diagnostic():
    df=pd.read_csv(ROOT/'results'/'TWIN_ANNULUS_SCHUR_SHELLS.csv')
    assert df.common_residual.min()>0 and df.difference_residual.min()>0

def test_pair_order_determinant_invariant():
    df=pd.read_csv(ROOT/'results'/'TWIN_SHELL_ORDER_SUMMARY.csv')
    assert df.sum_log_shell_determinants.max()-df.sum_log_shell_determinants.min()<1e-10

def test_pair_local_shells_order_dependent():
    df=pd.read_csv(ROOT/'results'/'TWIN_ANNULUS_SCHUR_SHELLS.csv')
    a=df[df.order=='outward'].difference_residual.to_numpy()
    b=df[df.order=='reverse'].difference_residual.to_numpy()
    assert np.linalg.norm(a-b)>1e-3

def test_positive_part_exact_nonlocality():
    x=J('results/JORDAN_POSITIVE_PART_EXACT_NO_GO.json')
    assert abs(x['compression_defect']-0.5)<1e-15

def test_actual_jordan_nonlocality():
    df=pd.read_csv(ROOT/'results'/'JORDAN_DIRECT_LIMIT_DEFECT.csv')
    assert df.Qplus_compression_defect.min()>0.05
    assert df.C_compression_defect.min()>0.1

def test_C2_is_contraction():
    x=J('results/JULIA_DEFECT_COMPATIBILITY_NO_GO.json')
    assert x['C2_norm']<1

def test_C_extension_exact():
    x=J('results/JULIA_DEFECT_COMPATIBILITY_NO_GO.json')
    assert x['C_extension_error']<1e-15

def test_defect_port_not_compatible():
    x=J('results/JULIA_DEFECT_COMPATIBILITY_NO_GO.json')
    assert x['defect_port_mismatch']>0.1

def test_hyperbolic_pair_indefinite():
    x=J('results/HYPERBOLIC_TWO_BOUNDARY_OBSTRUCTION.json')
    assert min(x['eigenvalues'])<0 and not x['hilbert_fillable']

def test_hyperbolic_a():
    x=J('results/HYPERBOLIC_TWO_BOUNDARY_OBSTRUCTION.json')
    assert abs(x['hyperbolic_excess_a']-math.acosh(1.05))<1e-15

def test_delayed_negative_cell():
    x=J('results/DELAYED_NEGATIVE_CELL_OBSTRUCTION.json')
    assert x['first_indefinite_prefix_size']==37
    assert x['new_schur_residual']<0

def test_order_logdet_invariant():
    df=pd.read_csv(ROOT/'results'/'CAUSAL_SHELL_ORDER_DIAGNOSTIC.csv')
    assert df.logdet.max()-df.logdet.min()<1e-10

def test_order_shells_differ():
    z=np.load(ROOT/'data'/'CAUSAL_SHELL_PIVOTS.npz')
    assert np.linalg.norm(z['natural']-z['reverse'])>1e-3

def test_proof_ledger_open():
    df=pd.read_csv(ROOT/'results'/'PROOF_LEDGER.csv')
    assert np.any(df.status=='OPEN')

def test_next_gate(): assert J('results/FINAL_STATUS.json')['next_gate'].endswith('v0.31M')

def test_report_honesty():
    t=(ROOT/'REPORT_PL.md').read_text(encoding='utf-8')
    assert 'RH_PROVED = false' in t and 'Nie jest to nowy dowód RH' in t
