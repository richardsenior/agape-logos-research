from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from src.protocol import ROOT,load_config,file_sha256
from src.ring_foliation import relational_lift,fit_linear_projection,apply_projection_residual
from src.measured_crystallizer import relative_gain,ridge_fit,ridge_predict
from src.measured_data import load_silverbox_development

def test_relational_lift_is_centered_and_shift_equivariant():
    rng=np.random.default_rng(1);x=rng.normal(size=(100,12));z=relational_lift(x)
    assert np.max(np.abs(z.mean(axis=1)))<1e-12
    assert np.max(np.abs(relational_lift(np.roll(x,4,axis=1))-np.roll(z,4,axis=1)))<1e-12

def test_measured_window_schema_is_causal():
    env=load_silverbox_development()[0]
    assert env.base.shape[1]==36
    assert env.floors[0].shape[1]==12
    assert env.target.shape[1]==12
    assert len(env.base)==len(env.target)==len(env.group_ids)

def test_candidate_quotient_removes_old_span():
    rng=np.random.default_rng(2);w=rng.normal(size=(1000,8));z=w@rng.normal(size=(8,5))+rng.normal(size=(1000,5))
    c=fit_linear_projection(w,z,1e-10);r=apply_projection_residual(w,z,c)
    wb=np.column_stack([np.ones(len(w)),w])
    assert np.linalg.norm(wb.T@r)/len(w)<1e-8

def test_ridge_is_deterministic():
    rng=np.random.default_rng(3);x=rng.normal(size=(300,7));y=rng.normal(size=(300,2))
    a=ridge_fit(x,y,1e-5);b=ridge_fit(x,y,1e-5)
    assert np.array_equal(a,b)
    assert np.array_equal(ridge_predict(x,a),ridge_predict(x,b))

def test_relative_gain_sign():
    assert relative_gain(2.0,1.0)>0
    assert relative_gain(1.0,2.0)<0

def test_core_hash_is_frozen():
    cfg=load_config()
    assert file_sha256(ROOT/'src'/'mrk_core.py')==cfg['architecture']['v07b_core_sha256']

def test_controls_have_expected_decisions():
    d=json.loads((ROOT/'results'/'control_summary.json').read_text())
    assert d['positive_rank1']['selected_ranks']==[1]
    assert d['positive_rank2']['selected_ranks']==[2]
    assert d['null']['selected_ranks']==[]

def test_near_degenerate_basis_abstains_axiswise():
    d=json.loads((ROOT/'results'/'control_summary.json').read_text())['near_degenerate_subspace_stress']
    assert d['classification']=='RANK_2_SUBSPACE_NECESSARY_AXIS_BASIS_AMBIGUOUS'
    assert d['median_min_subspace_cosine']>0.99
    assert d['median_best_axiswise_cosine']<0.95

def test_raw_audit_is_conservative():
    d=json.loads((ROOT/'results'/'summary.json').read_text())
    assert d['verdict']=='PASS_CONSERVATIVE_NO_BIRTH'
    assert d['raw_emitted_axis_count']==0
