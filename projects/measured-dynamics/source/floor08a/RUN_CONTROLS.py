
from __future__ import annotations
import json,sys,copy
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))

from src.measured_data import load_silverbox_development,load_silverbox_holdouts,WindowEnvironment
from src.measured_crystallizer import (
    MeasuredCrystallizer,ridge_fit,ridge_predict,fit_rank_path,abs_cosine
)
from src.ring_foliation import harmonic_vector,apply_projection_residual,fit_linear_projection
from src.protocol import load_config,write_json

def clone_target(env,target):
    return WindowEnvironment(env.name,env.base,env.floors,np.asarray(target,float),
                             env.group_ids,env.phase_ids,env.time_ids)

def measured_axis_injection(envs,holdout,amplitude,rank=1):
    qs=[
        harmonic_vector(12,2,0.30,"cos"),
        harmonic_vector(12,4,-0.10,"sin"),
    ][:rank]
    qos=[
        harmonic_vector(12,3,-0.20,"sin"),
        harmonic_vector(12,5,0.15,"cos"),
    ][:rank]
    w=np.vstack([np.column_stack([e.base]+e.floors[:1]) for e in envs.values()])
    coefs=[];stds=[]
    for q in qs:
        raw=np.concatenate([e.floors[1]@q for e in envs.values()])
        cf=ridge_fit(w,raw[:,None],1e-7)
        residual=raw-ridge_predict(w,cf).ravel()
        coefs.append(cf);stds.append(float(np.std(residual)+1e-12))
    out={}
    for k,e in envs.items():
        ww=np.column_stack([e.base]+e.floors[:1]);target=e.target.copy()
        for q,qo,cf,sd in zip(qs,qos,coefs,stds):
            coordinate=(e.floors[1]@q-ridge_predict(ww,cf).ravel())/sd
            target+=float(amplitude)*coordinate[:,None]*qo[None,:]
        out[k]=clone_target(e,target)
    wh=np.column_stack([holdout.base]+holdout.floors[:1]);ht=holdout.target.copy()
    for q,qo,cf,sd in zip(qs,qos,coefs,stds):
        coordinate=(holdout.floors[1]@q-ridge_predict(wh,cf).ravel())/sd
        ht+=float(amplitude)*coordinate[:,None]*qo[None,:]
    return out,clone_target(holdout,ht)

def degenerate_subspace_stress(envs,seed=20260808):
    keys=sorted(envs)
    x=np.vstack([envs[k].base for k in keys])
    z=np.vstack([envs[k].floors[1] for k in keys])
    w=np.vstack([np.column_stack([envs[k].base]+envs[k].floors[:1]) for k in keys])
    proj=fit_linear_projection(w,z,1e-7)
    zp=apply_projection_residual(w,z,proj)
    u,s,vt=np.linalg.svd(zp,full_matrices=False)
    q1=harmonic_vector(12,3,0.1,"cos")
    q2=harmonic_vector(12,5,-0.2,"sin")
    residual=u[:,0,None]/s[0]*q1[None,:]+u[:,1,None]/s[1]*q2[None,:]
    residual*=0.20/(np.std(residual)+1e-12)
    base_coef=ridge_fit(x,np.vstack([envs[k].target for k in keys]),2e-5)
    base=ridge_predict(x,base_coef)
    rng=np.random.default_rng(seed)
    target=base+residual+0.01*rng.normal(size=base.shape)
    cross=zp.T@(target-ridge_predict(x,ridge_fit(x,target,2e-5)))/len(x)
    uc,sc,_=np.linalg.svd(cross,full_matrices=False)
    canonical=uc[:,:2]
    subspace=[];individual=[]
    starts=np.cumsum([0]+[len(envs[k].base) for k in keys])
    for b in range(24):
        idxs=[]
        brng=np.random.default_rng(seed+101*b)
        for i,k in enumerate(keys):
            e=envs[k];groups=np.unique(e.group_ids)
            chosen=brng.choice(groups,size=max(1,int(np.ceil(.78*len(groups)))),replace=False)
            local=np.flatnonzero(np.isin(e.group_ids,chosen))+starts[i]
            idxs.append(local)
        idx=np.concatenate(idxs)
        fit=fit_rank_path(x[idx],target[idx],z[idx],w[idx],2,2e-5,1e-7)
        q=fit.directions[:,:2]
        sv=np.linalg.svd(canonical.T@q,compute_uv=False)
        subspace.append(float(np.min(sv)))
        direct=max(
            min(abs_cosine(canonical[:,0],q[:,0]),abs_cosine(canonical[:,1],q[:,1])),
            min(abs_cosine(canonical[:,0],q[:,1]),abs_cosine(canonical[:,1],q[:,0])),
        )
        individual.append(float(direct))
    return {
        "singular_values":sc[:3].tolist(),
        "singular_ratio_2_to_1":float(sc[1]/(sc[0]+1e-15)),
        "median_min_subspace_cosine":float(np.median(subspace)),
        "minimum_subspace_cosine":float(np.min(subspace)),
        "median_best_axiswise_cosine":float(np.median(individual)),
        "classification":"RANK_2_SUBSPACE_NECESSARY_AXIS_BASIS_AMBIGUOUS"
            if sc[1]/sc[0]>=0.90 and np.median(subspace)>=0.95 and np.median(individual)<0.95
            else "RANK_2_STRESS_INCONCLUSIVE",
    }

if __name__=="__main__":
    cfg=load_config()
    # Injected controls live at the first candidate depth.  Restricting their
    # audit to that depth changes neither the detector nor any threshold and
    # avoids recomputing irrelevant higher-depth random controls.
    control_cfg=copy.deepcopy(cfg)
    control_cfg["constructor"]["max_candidate_depth"]=1
    m=MeasuredCrystallizer(control_cfg)
    envs=load_silverbox_development();hold=load_silverbox_holdouts()["SNLS_UNSEEN"]
    amp=float(cfg["measured_carrier_controls"]["positive_axis_amplitude"])

    positive_env,positive_hold=measured_axis_injection(envs,hold,amp,1)
    positive=m.discover("MEASURED_CARRIER_POSITIVE_RANK1",positive_env)
    pos_stage=next(s for s in positive.stages if s.rank>0)
    pos_hold=m.evaluate_holdout(pos_stage,positive_hold,"POSITIVE_SNLS_HOLDOUT")

    rank2_env,rank2_hold=measured_axis_injection(envs,hold,amp,2)
    rank2=m.discover("MEASURED_CARRIER_POSITIVE_RANK2",rank2_env)
    rank2_stage=next(s for s in rank2.stages if s.rank>0)
    rank2_holdout=m.evaluate_holdout(rank2_stage,rank2_hold,"RANK2_SNLS_HOLDOUT")

    # Null measured-carrier control: a frozen linear readout plus independent noise.
    x=np.vstack([e.base for e in envs.values()])
    y=np.vstack([e.target for e in envs.values()])
    coef=ridge_fit(x,y,float(cfg["constructor"]["ridge"]))
    rng=np.random.default_rng(int(cfg["measured_carrier_controls"]["control_seed"]))
    null={}
    for k,e in envs.items():
        pred=ridge_predict(e.base,coef)
        target=pred+float(cfg["measured_carrier_controls"]["null_noise_sigma"])*rng.normal(size=pred.shape)
        null[k]=clone_target(e,target)
    null_result=m.discover("MEASURED_CARRIER_NULL",null)

    deg=degenerate_subspace_stress(envs,int(cfg["measured_carrier_controls"]["control_seed"]))

    result={
        "positive_rank1":{
            "selected_ranks":positive.global_ranks,
            "decision":positive.stop_reason,
            "development_first_axis":positive.stages[0].axis_certificates[0].__dict__,
            "holdout":{**pos_hold.__dict__,"axis_witnesses":[q.__dict__ for q in pos_hold.axis_witnesses]},
        },
        "positive_rank2":{
            "selected_ranks":rank2.global_ranks,
            "decision":rank2.stop_reason,
            "holdout":{**rank2_holdout.__dict__,"axis_witnesses":[q.__dict__ for q in rank2_holdout.axis_witnesses]},
        },
        "null":{
            "decision":null_result.stop_reason,
            "selected_ranks":null_result.global_ranks,
            "any_contextual":bool(null_result.contextual_depths),
        },
        "near_degenerate_subspace_stress":deg,
    }
    write_json(ROOT/"results"/"control_summary.json",result)
    print(json.dumps(result,indent=2,sort_keys=True))
