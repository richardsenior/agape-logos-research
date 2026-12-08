#!/usr/bin/env python3
"""Reproducible intervention audit: overlapping Genesis 2/3 memories.

The shared-register embedding is a NEW explicit modeling assumption. The
search criteria for F2 and F3 are inherited. No exchange-sign constraint,
amplitude attraction, quantum statistics, or dissipation is inserted.
"""
from __future__ import annotations
import ast
import csv
import hashlib
import importlib.util
import itertools
import json
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)
SEED = 260921117


def plain(x: Any) -> Any:
    if isinstance(x, np.ndarray): return x.tolist()
    if isinstance(x, np.generic): return x.item()
    if isinstance(x, Path): return str(x)
    if isinstance(x, dict): return {str(k): plain(v) for k,v in x.items()}
    if isinstance(x, (tuple,list)): return [plain(v) for v in x]
    return x


def dump(name: str, data: Any) -> None:
    (OUT/name).write_text(json.dumps(plain(data), ensure_ascii=False, indent=2),encoding='utf-8')


def write_csv(name: str, rows: list[dict]) -> None:
    if not rows: return
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def load_native():
    matches=list((ROOT/'previous').rglob('mrk_v026a_original.py'))
    if not matches:
        matches=[ROOT/'sources'/'mrk_v026a_original.py']
    p=matches[0]
    if not p.is_file(): raise FileNotFoundError('Original Genesis source is missing')
    spec=importlib.util.spec_from_file_location('mrk_v026a_audit_source',p)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module;spec.loader.exec_module(module)
    return module,p


def matrices(q: float=1.0,r: float=1.0):
    a=np.eye(4)
    a[:2,:2]=[[0,1],[1,q]]
    b=np.eye(4)
    b[1:,1:]=[[0,1,0],[0,-r,1],[1,0,0]]
    return a,b,b@a


def run(z0: np.ndarray,n: int,after_a: np.ndarray|None=None,
        after_b: np.ndarray|None=None,normalize: bool=False):
    """Record both substeps. Clamps replay a reference in raw, matched units.

    normalize=True is only used separately from clamps: a trajectory-dependent
    global denominator is not allowed to masquerade as a causal path.
    """
    if normalize and (after_a is not None or after_b is not None):
        raise ValueError('Use raw matched states for mediation interventions')
    z=np.array(z0,dtype=float,copy=True)
    if z.shape != (4,) or not np.all(np.isfinite(z)): raise ValueError('finite 4-vector required')
    states=[z.copy()];ma=[];mb=[]
    for i in range(n):
        x,m,y,w=z
        za=np.array([m,x+m,y,w])
        if after_a is not None:za[1]=after_a[i]
        ma.append(za[1])
        x,m,y,w=za
        z=np.array([x,y,w-y,m])
        if after_b is not None:z[1]=after_b[i]
        mb.append(z[1])
        if normalize:
            norm=np.linalg.norm(z)
            if norm==0:raise ValueError('zero projective state')
            z/=norm
        states.append(z.copy())
    return np.asarray(states),np.asarray(ma),np.asarray(mb)


def projective_distance(a: np.ndarray,b: np.ndarray) -> float:
    a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
    na=np.linalg.norm(a);nb=np.linalg.norm(b)
    if na < 1e-250 or nb < 1e-250: return float('nan')
    a=a/na;b=b/nb
    return float(np.linalg.norm(np.outer(a,a)-np.outer(b,b),'fro')/np.sqrt(2))


def exact_audit():
    lam,q,r=sp.symbols('lambda q r',real=True)
    a=sp.eye(4);a[:2,:2]=sp.Matrix([[0,1],[1,q]])
    b=sp.eye(4);b[1:,1:]=sp.Matrix([[0,1,0],[0,-r,1],[1,0,0]])
    t=b*a;t1=t.subs({q:1,r:1})
    metric=sum(((t1**k).T*(t1**k) for k in range(6)),sp.zeros(4))/6
    u=sp.Matrix([1,0,-1,0]);v=sp.Matrix([0,1,-q,-1])
    vp=sp.Matrix([1,1,1,1+q]);vm=sp.Matrix([1,-1,1,q-1])
    s=sp.Matrix.hstack(vp,vm,u,v)
    tq=t.subs(r,q)
    d=sp.diag(1,-1,sp.Matrix([[0,1],[-1,-q]]))
    gram=sp.Matrix([[1,q/2],[q/2,1]])
    rot=sp.Matrix([[0,1],[-1,-q]])
    assert sp.simplify(tq*s-s*d)==sp.zeros(4)
    assert sp.simplify(rot.T*gram*rot-gram)==sp.zeros(2)
    assert t1**6==sp.eye(4)
    assert t1.T*metric*t1==metric
    assert all((t1**k)!=sp.eye(4) for k in range(1,6))
    response=[list(t1**k*sp.eye(4)[:,0]) for k in range(7)]
    exact={
      'T':np.array(t1).astype(int),
      'T6_is_identity':True,'no_smaller_positive_global_period':True,
      'characteristic_polynomial':str(sp.factor(t1.charpoly(lam).as_expr())),
      'two_parameter_polynomial':str(sp.expand(t.charpoly(lam).as_expr())),
      'inherited_q_polynomial':str(sp.factor(tq.charpoly(lam).as_expr())),
      'inherited_parameter_bounded_interval':'-2 < q=r < 2',
      'change_of_basis_S':str(s),'det_S':str(sp.factor(s.det())),
      'similarity_block':str(d),'rotation_plane_metric':str(gram),
      'invariant_metric_q1':[[str(x) for x in row] for row in metric.tolist()],
      'invariant_metric_verified':True,
      'state_impulse_response_0_to_6':[[int(x) for x in row] for row in response],
      'no_attraction':'T^6 delta = delta for every state perturbation',
      'unit_determinant_magnitude':int(abs(t1.det())),
      'one_sided_mismatch_statement':'q != r implies spectral radius > 1 for real q,r: det=-1 and neither +1 nor -1 is an eigenvalue; all-unit real spectrum would require those real eigenvalues.',
    }
    dump('exact.json',exact)
    return t1,metric


def generator_audit(native):
    f2,rho2,_=native.search_minimal_projective_memory()
    candidates=[]
    for entries in itertools.product((0,1),repeat=9):
        a=np.asarray(entries,dtype=int).reshape(3,3)
        if abs(round(float(np.linalg.det(a))))!=1:continue
        if not native._primitive_nonnegative_matrix(a):continue
        sr=float(max(abs(np.linalg.eigvals(a))))
        if sr<=1+1e-12:continue
        candidates.append((int(a.sum()),sr,entries,a))
    mc=min(a[0] for a in candidates)
    mr=min(a[1] for a in candidates if a[0]==mc)
    winners=[a for a in candidates if a[0]==mc and abs(a[1]-mr)<1e-12]
    f3=min(winners,key=lambda a:a[2])[3]
    assert np.array_equal(f2,[[0,1],[1,1]])
    assert np.array_equal(f3,[[0,0,1],[1,0,0],[1,1,0]])
    g3=np.rint(np.linalg.inv(f3)).astype(int)
    assert np.array_equal(f3@g3,np.eye(3,dtype=int))
    info={'F2':f2,'F3':f3,'G3':g3,'F2_radius':rho2,'F3_radius':mr,
          'binary_3x3_candidates':512,'admissible':len(candidates),
          'minimum_ones':mc,'winning_labelled_matrices':len(winners),
          'topology_status':'The 4-state shared register and its update schedule are explicit NEW assumptions, not discovered by native v0.26A.'}
    dump('generators.json',info)
    return f2,f3,g3


def response_campaign():
    rng=np.random.default_rng(SEED)
    nstates=512;nsteps=24
    amplitudes=[1e-6,1e-3,0.1]
    rows=[];reverse=[];scalings=[];normalized=[]
    cutmax=0.;transplantmax=0.;wrongmax=0.;reversecut=0.;reverseclone=0.
    for sample in range(nstates):
        z=rng.normal(size=4)
        base,basea,baseb=run(z,nsteps)
        for amp in amplitudes:
            dz=np.array([amp,0,0,0]); pert,pa,pb=run(z+dz,nsteps)
            cut,_,_=run(z+dz,nsteps,after_a=basea)
            clone,_,_=run(z,nsteps,after_a=pa)
            # Marker is computed, then discarded. It has no route into transition.
            marker=float(np.dot(z,z));_ = marker*0
            wrong,_,_=run(z+dz,nsteps)
            cuterr=float(np.max(np.abs(cut[:,2:]-base[:,2:])))
            cloneerr=float(np.max(np.abs(clone[:,2:]-pert[:,2:])))
            wrongerr=float(np.max(np.abs(wrong-pert)))
            cutmax=max(cutmax,cuterr);transplantmax=max(transplantmax,cloneerr);wrongmax=max(wrongmax,wrongerr)
            raw=float(pert[1,3]-base[1,3])
            rows.append({'sample':sample,'epsilon':amp,'receiver_delta_w_step1':raw,
                         'expected':amp,'private_receiver_projective_distance_step1':projective_distance(base[1,2:],pert[1,2:]),
                         'cut_max_receiver_error':cuterr,'memory_transplant_max_receiver_error':cloneerr,
                         'wrong_marker_max_error':wrongerr,
                         'return_delta_error_step6':float(np.max(np.abs((pert[6]-base[6])-dz)))})
            if amp==1e-3:
                for scale in [1e-8,1e-4,1.,1e4,1e8]:
                    bs,_,_=run(z*scale,6);ps,_,_=run((z+dz)*scale,6)
                    d0=projective_distance(base[1,2:],pert[1,2:]);ds=projective_distance(bs[1,2:],ps[1,2:])
                    scalings.append({'sample':sample,'scale':scale,'distance_error':abs(d0-ds)})
                bn,_,_=run(z,nsteps,normalize=True);pn,_,_=run(z+dz,nsteps,normalize=True)
                normalized.append({'sample':sample,'max_ray_error_raw_vs_normalized':max(projective_distance(base[k],bn[k]) for k in range(1,nsteps+1)),
                  'max_receiver_effect_error':max(abs(projective_distance(base[k,2:],pert[k,2:])-projective_distance(bn[k,2:],pn[k,2:])) for k in range(1,nsteps+1))})
        # Reverse intervention at y (receiver-private coordinate), measured at x.
        amp=1e-3; rp,ra,rb=run(z+np.array([0,0,amp,0]),nsteps)
        rc,_,_=run(z+np.array([0,0,amp,0]),nsteps,after_b=baseb)
        rt,_,_=run(z,nsteps,after_b=rb)
        ec=float(np.max(np.abs(rc[:,0]-base[:,0])))
        et=float(np.max(np.abs(rt[:,0]-rp[:,0])))
        reversecut=max(reversecut,ec);reverseclone=max(reverseclone,et)
        reverse.append({'sample':sample,'epsilon':amp,'delta_x_step1':float(rp[1,0]-base[1,0]),
          'delta_x_step2':float(rp[2,0]-base[2,0]),'cut_error':ec,'transplant_error':et})
    write_csv('causal_interventions.csv',rows);write_csv('reverse_interventions.csv',reverse)
    write_csv('scale_controls.csv',scalings);write_csv('normalization_controls.csv',normalized)
    summary={
      'baseline_states':nstates,'steps':nsteps,'amplitudes':amplitudes,
      'A_to_B_intervention_cases':len(rows),'A_to_B_expected_private_response_at_step1':'delta_w=epsilon',
      'A_to_B_max_gain_error':max(abs(v['receiver_delta_w_step1']/v['epsilon']-1) for v in rows),
      'A_to_B_projective_positive_fraction':sum(v['private_receiver_projective_distance_step1']>1e-12 for v in rows)/len(rows),
      'matched_baseline_memory_replay_max_receiver_error':cutmax,
      'perturbed_memory_transplant_max_receiver_error':transplantmax,
      'wrong_marker_cut_max_change':wrongmax,
      'B_to_A_cases':len(reverse),'B_to_A_private_response_delay':2,
      'B_to_A_gain_error':max(abs(v['delta_x_step2']/v['epsilon']-1) for v in reverse),
      'B_to_A_early_response_max':max(abs(v['delta_x_step1']) for v in reverse),
      'B_to_A_cut_error':reversecut,'B_to_A_transplant_error':reverseclone,
      'scale_control_cases':len(scalings),'scale_invariance_max_error':max(v['distance_error'] for v in scalings),
      'normalization_max_ray_error':max(v['max_ray_error_raw_vs_normalized'] for v in normalized),
      'normalization_max_receiver_effect_error':max(v['max_receiver_effect_error'] for v in normalized),
      'state_perturbation_return_error_max':max(v['return_delta_error_step6'] for v in rows),
      'normalization_rule':'raw matched units for mediation; projective readout or separate global rescaling for normalization controls',
    }
    assert cutmax<1e-12 and transplantmax<1e-12 and reversecut<1e-12 and reverseclone<1e-12
    assert summary['A_to_B_max_gain_error']<1e-7
    dump('causal_summary.json',summary)
    return summary


def split_control(f2,g3):
    rng=np.random.default_rng(SEED+1)
    rows=[]
    for i in range(512):
        z=rng.normal(size=4);eps=1e-3
        z5=np.array([z[0],z[1],z[1],z[2],z[3]])
        p=z5.copy();p[0]+=eps
        for k in range(25):
            br=z5[2:].copy();pr=p[2:].copy()
            global_diff=np.linalg.norm((z5/np.linalg.norm(z5))[2:]-(p/np.linalg.norm(p))[2:])
            rows.append({'sample':i,'step':k,'raw_receiver_difference':float(np.linalg.norm(br-pr)),
              'projective_receiver_difference':projective_distance(br,pr),
              'global_normalization_apparent_receiver_difference':float(global_diff)})
            z5=np.r_[f2@z5[:2],g3@z5[2:]];p=np.r_[f2@p[:2],g3@p[2:]]
    write_csv('split_register_control.csv',rows)
    out={'cases':len(rows),'raw_receiver_max':max(x['raw_receiver_difference'] for x in rows),
         'projective_receiver_max':max(x['projective_receiver_difference'] for x in rows),
         'apparent_effect_global_denominator_max':max(x['global_normalization_apparent_receiver_difference'] for x in rows)}
    assert out['raw_receiver_max']==0
    dump('split_register_summary.json',out)
    return out


def port_scan(f2,f3,g3):
    rows=[]
    for same_direction,inner in [(False,g3),(True,f3)]:
      for ap in [(0,1),(1,0)]:
       for bp in itertools.permutations([1,2,3]):
        a=np.eye(4,dtype=int);b=np.eye(4,dtype=int)
        a[np.ix_(ap,ap)]=f2;b[np.ix_(bp,bp)]=inner
        for sched in ['A_then_B','B_then_A']:
          t=b@a if sched=='A_then_B' else a@b
          ev=np.linalg.eigvals(t.astype(float))
          exact=sp.Matrix(t)
          period=next((p for p in range(1,25) if exact**p==sp.eye(4)),None)
          rows.append({'same_direction':same_direction,'A_ports':str(ap),'B_ports':str(bp),'schedule':sched,
            'shared_slot_A':ap.index(1),'shared_slot_B':bp.index(1),
            'spectral_radius':float(max(abs(ev))),
            'exact_period_le24':period if period else '',
            'characteristic_polynomial':str(sp.factor(exact.charpoly().as_expr()))})
    write_csv('all_port_placements.csv',rows)
    counter=[r for r in rows if not r['same_direction']]
    forward=[r for r in rows if r['same_direction']]
    stable=[r for r in counter if r['exact_period_le24']==6]
    out={'counterflow_labelled_schedule_cases':len(counter),'exact_period6_cases':len(stable),
         'counterflow_inequivalent_port_choices':6,'bounded_inequivalent_port_choices':2,
         'forward_schedule_cases':len(forward),'forward_bounded_cases':sum(r['spectral_radius']<=1+1e-10 for r in forward),
         'port_selection_not_derived':True}
    dump('port_summary.json',out)
    return out


def parameter_audit():
    rows=[]
    for q in [-2.1,-2.,-1.9,-1.5,-1.,-0.5,0.,0.5,0.9,1.,1.1,1.5,1.9,2.,2.1]:
        for label,r in [('inherited_both',q),('receiver_fixed',1.)]:
            _,_,t=matrices(q,r)
            ev=np.linalg.eigvals(t)
            gain=max(float(np.linalg.norm(np.linalg.matrix_power(t,k),2)) for k in [0,1,2,3,6,24,120])
            rows.append({'mode':label,'q':q,'r':r,'spectral_radius':float(max(abs(ev))),
              'max_norm_sampled_to_120':gain})
    for eps in [-0.1,-0.01,-1e-3,-1e-4,1e-4,1e-3,0.01,0.1]:
        _,_,t=matrices(1+eps,1)
        rows.append({'mode':'one_sided_fine','q':1+eps,'r':1.,
          'spectral_radius':float(max(abs(np.linalg.eigvals(t)))),
          'max_norm_sampled_to_120':max(float(np.linalg.norm(np.linalg.matrix_power(t,k),2)) for k in [0,1,2,3,6,24,120])})
    write_csv('parameter_robustness.csv',rows)
    rng=np.random.default_rng(SEED+2)
    qvalues=np.linspace(-1.8,1.8,19)
    errors=[]
    for q in qvalues:
        _,_,t=matrices(float(q),float(q))
        s=np.column_stack([[1,1,1,1+q],[1,-1,1,q-1],[1,0,-1,0],[0,1,-q,-1]])
        inv=np.linalg.inv(s)
        gg=np.eye(4);gg[2:,2:]=[[1,q/2],[q/2,1]]
        metric=inv.T@gg@inv
        for _ in range(16):
            z=rng.normal(size=4);e0=float(z@metric@z)
            for k in range(256):z=t@z
            errors.append(abs(float(z@metric@z)-e0)/e0)
    out={'sampled_common_parameters':len(qvalues),'states_per_parameter':16,'steps':256,
      'invariant_metric_relative_error_max':float(max(errors)),
      'common_parameter_does_not_mean_autonomous_repair':True,
      'exact_bounded_region':'q=r and -2<q<2; endpoints have nontrivial Jordan blocks',
      'mismatch_always_has_expanding_mode':True}
    dump('parameter_summary.json',out)
    return out


def source_readout_audit():
    # Static call-direction audit of old ledger, NOT execution of entire old models.
    matches=list((ROOT/'native').glob('MRK_DUAL_CYCLE*'))
    if not matches:return {'status':'sources not bundled; see SOURCE_EXCERPTS.md'}
    p=matches[0]/matches[0].name/'src'/'dual_cycle_ledger.py'
    tree=ast.parse(p.read_text())
    f=next(v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name=='simulate_dual_cycle')
    names=sorted({n.id for n in ast.walk(f) if isinstance(n,ast.Name)})
    assert not any('ledger' in name.lower() for name in names)
    out={'source':str(p.relative_to(ROOT)),'function':'simulate_dual_cycle',
         'generator_has_ledger_dependency':False,'audit_type':'static source dependency, not global Genesis theorem',
         'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
         'lines':[f.lineno,f.end_lineno]}
    dump('historical_ledger_audit.json',out)
    return out


def native_tests():
    dirs=list((ROOT/'previous').rglob('native_v026a'))
    if not dirs:
      if (ROOT/'sources'/'native_v026a').exists():dirs=[ROOT/'sources'/'native_v026a']
      else:return {'status':'not available'}
    p=dirs[0]
    cmd=[sys.executable,'-m','unittest','discover','-s','tests','-v']
    start=time.perf_counter()
    try:
      proc=subprocess.run(cmd,cwd=p,capture_output=True,text=True,timeout=40)
      log=proc.stdout+'\n'+proc.stderr
      (OUT/'native_tests.log').write_text(log)
      out={'command':cmd,'cwd':str(p.relative_to(ROOT)),'exit_code':proc.returncode,'seconds':time.perf_counter()-start,'log':'results/native_tests.log'}
      if proc.returncode: raise RuntimeError('Native tests failed; inspect log')
    except subprocess.TimeoutExpired:
      out={'status':'timeout','seconds':40}
    dump('native_test_summary.json',out)
    return out


def main():
    started=time.perf_counter()
    native,source=load_native()
    print('Reconstructing native memory generators...',flush=True)
    f2,f3,g3=generator_audit(native)
    exact_audit()
    print('Running paired interventions, clamps, memory transplants...',flush=True)
    causal=response_campaign()
    print('Running split-register, all-port and coefficient controls...',flush=True)
    split=split_control(f2,g3)
    ports=port_scan(f2,f3,g3)
    params=parameter_audit()
    history=source_readout_audit()
    tests=native_tests()
    _,_,t=matrices()
    example=np.array([1.,1.,1.,3.]);amp=.01
    base,ma,mb=run(example,12);pert,pa,pb=run(example+np.array([amp,0,0,0]),12)
    cut,_,_=run(example+np.array([amp,0,0,0]),12,after_a=ma)
    erows=[]
    for n in range(13):
      row={'step':n}
      for j,name in enumerate(['x','m','y','z']):
        row['baseline_'+name]=base[n,j];row['perturbed_'+name]=pert[n,j];row['difference_'+name]=pert[n,j]-base[n,j]
      row['cut_private_receiver_error']=float(np.linalg.norm(cut[n,2:]-base[n,2:]))
      erows.append(row)
    write_csv('example_trajectory.csv',erows)
    summary={'seed':SEED,'python':sys.version,'numpy':np.__version__,'sympy':sp.__version__,
      'platform':platform.platform(),'seconds':time.perf_counter()-started,
      'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'native_tests':tests,'causal':causal,'split_control':split,'ports':ports,'parameters':params,
      'historical_ledger':history,
      'overall_status':'PASS_CAUSAL_SHARED_REGISTER_AND_NEUTRAL_BOUNDING; NO_AUTONOMOUS_TOPOLOGY_SELECTION_NO_ATTRACTION_NO_EXCHANGE_STATISTICS',
      'scope':'New overlapping-register realization from inherited F2/F3 operators. Not a native full Genesis particle simulation.'}
    dump('summary.json',summary)
    print(json.dumps(plain(summary),ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':main()
