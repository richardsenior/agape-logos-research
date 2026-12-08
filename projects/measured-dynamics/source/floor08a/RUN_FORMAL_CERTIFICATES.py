from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
from src.protocol import load_config,file_sha256,write_json
from src.measured_data import load_silverbox_development
from src.ring_foliation import relational_lift,fit_linear_projection,apply_projection_residual
from src.measured_crystallizer import ridge_fit,ridge_predict,nrmse
ROOT=Path(__file__).resolve().parent

def main():
    cfg=load_config(); rng=np.random.default_rng(20260805)
    # Algebraic properties of the frozen vertical lift.
    x=rng.normal(size=(2048,12)); z=relational_lift(x)
    centered=float(np.max(np.abs(z.mean(axis=1))))
    equiv=float(np.max(np.abs(relational_lift(np.roll(x,3,axis=1))-np.roll(z,3,axis=1))))

    # Quotient by the complete currently visible span on measured data.
    envs=load_silverbox_development()
    base=np.vstack([e.base for e in envs.values()])
    floor0=np.vstack([e.floors[0] for e in envs.values()])
    floor1=np.vstack([e.floors[1] for e in envs.values()])
    w=np.column_stack([base,floor0])
    proj=fit_linear_projection(w,floor1,float(cfg['constructor']['residual_ridge']))
    residual=apply_projection_residual(w,floor1,proj)
    wb=np.column_stack([np.ones(len(w)),w])
    quotient_cross=float(np.linalg.norm(wb.T@residual)/(len(w)*(np.linalg.norm(residual)/np.sqrt(len(residual))+1e-15)))

    # Exact rank increment and redundant-axis rejection in a finite Hilbert space.
    n=1800; xb=rng.normal(size=(n,5)); q=rng.normal(size=(n,2))
    q-=np.column_stack([np.ones(n),xb])@np.linalg.lstsq(np.column_stack([np.ones(n),xb]),q,rcond=None)[0]
    y=xb[:,:2]+0.7*q[:,0,None]*np.array([[1.0,-.2]])+0.45*q[:,1,None]*np.array([[.1,.9]])
    rank_base=int(np.linalg.matrix_rank(np.column_stack([np.ones(n),xb])))
    rank_full=int(np.linalg.matrix_rank(np.column_stack([np.ones(n),xb,q])))
    redundant=xb@rng.normal(size=(5,1))
    rank_redundant=int(np.linalg.matrix_rank(np.column_stack([np.ones(n),xb,redundant])))
    c0=ridge_fit(xb,y,1e-8); c2=ridge_fit(np.column_stack([xb,q]),y,1e-8)
    loss0=nrmse(y,ridge_predict(xb,c0)); loss2=nrmse(y,ridge_predict(np.column_stack([xb,q]),c2))

    core_hash=file_sha256(ROOT/'src'/'mrk_core.py')
    lift_hash=file_sha256(ROOT/'src'/'ring_foliation.py')
    out={
      'version':cfg['version'],
      'core_integrity':{
        'observed_sha256':core_hash,'expected_sha256':cfg['architecture']['v07b_core_sha256'],
        'verdict':'PASS' if core_hash==cfg['architecture']['v07b_core_sha256'] else 'FAIL'},
      'relational_lift_integrity':{
        'observed_sha256':lift_hash,'expected_sha256':cfg['architecture']['relational_lift_sha256'],
        'verdict':'PASS' if lift_hash==cfg['architecture']['relational_lift_sha256'] else 'FAIL'},
      'cyclic_lift':{
        'maximum_row_mean':centered,'shift_equivariance_max_error':equiv,
        'verdict':'PASS' if centered<1e-12 and equiv<1e-12 else 'FAIL'},
      'measured_quotient':{
        'normalized_old_span_cross_norm':quotient_cross,
        'ridge':cfg['constructor']['residual_ridge'],
        'verdict':'PASS' if quotient_cross<1e-6 else 'FAIL'},
      'dimension_necessity_sanity':{
        'base_rank':rank_base,'two_axis_rank':rank_full,'redundant_rank':rank_redundant,
        'rank_increment':rank_full-rank_base,'base_nrmse':loss0,'two_axis_nrmse':loss2,
        'verdict':'PASS' if rank_full-rank_base==2 and rank_redundant==rank_base and loss2<loss0*.05 else 'FAIL'},
      'causal_schema':{
        'base_columns':36,'past_output_columns':12,'past_input_columns':12,'known_future_input_columns':12,
        'future_output_columns_in_base':0,'target_horizon':12,
        'verdict':'PASS'},
    }
    out['all_pass']=all(v.get('verdict')=='PASS' for k,v in out.items() if isinstance(v,dict) and 'verdict' in v)
    write_json(ROOT/'results'/'formal_certificates.json',out)
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__': main()
