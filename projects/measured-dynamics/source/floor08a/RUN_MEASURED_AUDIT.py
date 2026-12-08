
from __future__ import annotations
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))

from src.measured_data import (
    load_silverbox_development,load_silverbox_holdouts,
    load_tanks_development,load_tanks_holdout,load_sequence
)
from src.measured_crystallizer import (
    MeasuredCrystallizer,fit_rank_path,evaluate_rank_path,nrmse,relative_gain,
    ridge_fit,ridge_predict,AxisCertificate
)
from src.protocol import load_config,write_json

def stage_diagnostic(model,envs,depth,certificate_dict=None):
    # Holdout diagnostics do not repeat the expensive model-selection loop.
    # They reconstruct the frozen canonical rank-1 direction once and use the
    # already completed development certificate stored in raw_discovery.json.
    x,y,z,w=model._maps(envs,depth,None)
    can=model._canonical(x,y,z,w)
    if certificate_dict is None:
        certs=[]
    else:
        certs=[AxisCertificate(**certificate_dict)]
    return model._freeze_stage(envs,depth,1,"REJECTED_RANK1_DIAGNOSTIC",can,certs,None)

def poly_features(x,ring=12,horizon=12):
    yh=x[:,:ring];uh=x[:,ring:2*ring]
    return np.column_stack([
        x,yh*yh,uh*uh,yh*uh,
        np.diff(yh,axis=1,prepend=yh[:,:1]),
        np.diff(uh,axis=1,prepend=uh[:,:1]),
    ])

def lag_windows(u,y,lag,horizon):
    xs=[];ys=[]
    for t in range(lag-1,len(y)-horizon):
        xs.append(np.concatenate([y[t-lag+1:t+1],u[t-lag+1:t+1],u[t+1:t+1+horizon]]))
        ys.append(y[t+1:t+1+horizon])
    return np.asarray(xs),np.asarray(ys)

if __name__=="__main__":
    cfg=load_config();m=MeasuredCrystallizer(cfg)
    silver_dev=load_silverbox_development()
    tanks_dev=load_tanks_development()
    raw_path=ROOT/"results"/"raw_discovery.json"
    if raw_path.exists():
        raw=json.loads(raw_path.read_text())
    else:
        silver=m.discover("SILVERBOX",silver_dev)
        tanks=m.discover("CASCADED_TANKS",tanks_dev)
        raw={"silverbox":silver.to_jsonable(),"cascaded_tanks":tanks.to_jsonable()}
        write_json(raw_path,raw)

    # All depths are audited on holdouts even when rejected.  These values are
    # diagnostics, not a second model-selection pass.
    holdout_rows=[]
    silver_h=load_silverbox_holdouts()
    for depth in range(1,int(cfg["constructor"]["max_candidate_depth"])+1):
        cert=raw["silverbox"]["stages"][depth-1]["axis_certificates"][0]
        st=stage_diagnostic(m,silver_dev,depth,cert)
        for name,env in silver_h.items():
            hr=m.evaluate_holdout(st,env,name)
            holdout_rows.append({"system":"SILVERBOX","accepted":False,**hr.__dict__,
                                 "axis_witnesses":[q.__dict__ for q in hr.axis_witnesses]})
    tanks_h=load_tanks_holdout()
    tanks_stages={}
    for depth in range(1,int(cfg["constructor"]["max_candidate_depth"])+1):
        cert=raw["cascaded_tanks"]["stages"][depth-1]["axis_certificates"][0]
        st=stage_diagnostic(m,tanks_dev,depth,cert);tanks_stages[depth]=st
        hr=m.evaluate_holdout(st,tanks_h,"TANKS_VALIDATION")
        holdout_rows.append({"system":"CASCADED_TANKS","accepted":False,**hr.__dict__,
                             "axis_witnesses":[q.__dict__ for q in hr.axis_witnesses]})

    # Long free-run for the strongest rejected tanks candidate (depth 2).
    tanks_seq=load_sequence("cascaded_tanks_holdout_sequence.npz")
    fr=m.simulate_free_run(tanks_stages[2],tanks_seq)
    np.savez_compressed(
        ROOT/"results"/"tanks_depth2_free_run.npz",
        base_prediction=fr.pop("base_prediction"),
        full_prediction=fr.pop("full_prediction"),
        truth=tanks_seq.y,
    )

    # Strong conventional controls on the same tanks validation record.
    split=np.load(ROOT/"data"/"splits"/"cascaded_tanks_series.npz",allow_pickle=False)
    ue,ye,uv,yv=(np.asarray(split[k],float) for k in ("u_est","y_est","u_val","y_val"))
    x12,y12=lag_windows(ue,ye,12,12); xv12,yv12=lag_windows(uv,yv,12,12)
    x24,y24=lag_windows(ue,ye,24,12); xv24,yv24=lag_windows(uv,yv,24,12)
    c12=ridge_fit(x12,y12,float(cfg["constructor"]["ridge"]))
    c24=ridge_fit(x24,y24,float(cfg["constructor"]["ridge"]))
    cp=ridge_fit(poly_features(x12),y12,float(cfg["constructor"]["ridge"]))
    base12=nrmse(yv12,ridge_predict(xv12,c12))
    extra24=nrmse(yv24,ridge_predict(xv24,c24))
    poly=nrmse(yv12,ridge_predict(poly_features(xv12),cp))
    conventional={
        "base_12_lag_nrmse":base12,
        "extra_24_lag_nrmse":extra24,
        "extra_24_gain_vs_base":relative_gain(base12,extra24),
        "polynomial_narx_nrmse":poly,
        "polynomial_gain_vs_base":relative_gain(base12,poly),
    }

    write_json(ROOT/"results"/"raw_holdout_diagnostics.json",{
        "holdout_depth_diagnostics":holdout_rows,
        "tanks_depth2_free_run":fr,
        "tanks_conventional_controls":conventional,
        "interpretation":"Rejected candidates were evaluated only to diagnose why the raw measured floor did not crystallize. They remain rejected."
    })

    def first_axis(stage):
        c=stage.axis_certificates[0]
        return {
            "depth":stage.depth,"status":c.status,"median_gain":c.median_gain,
            "environment_gains":c.environment_gains,"direction_stability":c.direction_stability,
            "orbit_readback":c.orbit_readback,"random_q95_gain":c.random_q95_gain,
        }
    summary={
        "silverbox_decision":raw["silverbox"]["stop_reason"],
        "silverbox_first_axis_by_depth":[{
            "depth":s["depth"],
            **{k:s["axis_certificates"][0][k] for k in ("status","median_gain","environment_gains","direction_stability","orbit_readback","random_q95_gain")}
        } for s in raw["silverbox"]["stages"]],
        "tanks_decision":raw["cascaded_tanks"]["stop_reason"],
        "tanks_first_axis_by_depth":[{
            "depth":s["depth"],
            **{k:s["axis_certificates"][0][k] for k in ("status","median_gain","environment_gains","direction_stability","orbit_readback","random_q95_gain")}
        } for s in raw["cascaded_tanks"]["stages"]],
        "tanks_depth2_free_run":fr,
        "tanks_conventional_controls":conventional,
        "discovery_cache_sha256":__import__("hashlib").sha256(raw_path.read_bytes()).hexdigest(),
    }
    write_json(ROOT/"results"/"measured_audit_summary.json",summary)
    print(json.dumps(summary,indent=2,sort_keys=True))
