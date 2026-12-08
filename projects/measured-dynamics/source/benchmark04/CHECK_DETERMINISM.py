from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
from dataclasses import fields
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from src.mrk_v04 import Model,fit_model,simulate
from src.benchmark_data import silverbox_official,cascaded_tanks_official
from src.bouc_wen_control import development_and_test


def load_model(path):
    return Model(**json.loads(path.read_text()))

def array_hash(*arrays):
    h=hashlib.sha256()
    for a in arrays:
        a=np.ascontiguousarray(a)
        h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()

def check_pred(model,series,path):
    z=np.load(path)
    pred,_=simulate(model,series.u,series.y[:series.initialization],n_init=series.initialization)
    max_abs=float(np.max(np.abs(pred-z['y_pred'])))
    return {'max_abs_difference':max_abs,'exact':bool(np.array_equal(pred,z['y_pred'])),'canonical_array_sha256':array_hash(series.u,series.y,pred,np.array([series.initialization],dtype=np.int64))}

def refit_from_model(m,u,y,max_rows):
    return fit_model(u,y,m.ops,p_short=m.p_short,p_long=m.p_long,delay=m.delay,ridge_alpha=m.ridge_alpha,cycle_alpha=m.cycle_alpha,variants=m.feature_variant,seed=m.seed,max_rows=max_rows)

def model_diff(a,b):
    vals=[]
    vals.append(abs(a.intercept-b.intercept))
    for name in ['coef','feature_mean','feature_std','random_matrix']:
        vals.append(float(np.max(np.abs(np.asarray(getattr(a,name))-np.asarray(getattr(b,name))))))
    for name in ['u_mean','u_std','y_mean','y_std']:
        vals.append(abs(getattr(a,name)-getattr(b,name)))
    return max(vals)

def main():
    cfg=json.loads((ROOT/'config/frozen_protocol.json').read_text())
    profiles=cfg['development_splits']
    sb_train,sb_tests=silverbox_official(); ct_train,ct_test=cascaded_tanks_official(); bt,bv,btest=development_and_test()
    bfu=np.concatenate([bt.u,bv.u]); bfy=np.concatenate([bt.y,bv.y])
    series_map={
      'silverbox':sb_tests,
      'cascaded_tanks':{'test':ct_test},
      'bouc_wen_control':{'test':btest},
    }
    records={}; all_exact=True
    for dataset,splits in series_map.items():
      for model_name in ['mrk_final','port_only','mechanism_ablation']:
        m=load_model(ROOT/'models'/f'{dataset}_{model_name}.json')
        for split,series in splits.items():
          stem=f'{dataset}__{split}__{model_name}.npz'
          # v0.4 stores simplified split name for non-Silverbox datasets.
          if dataset=='cascaded_tanks': stem=f'cascaded_tanks__test__{model_name}.npz'
          if dataset=='bouc_wen_control': stem=f'bouc_wen_control__test__{model_name}.npz'
          rec=check_pred(m,series,ROOT/'results'/'predictions'/stem)
          records[stem]=rec; all_exact &= rec['exact']
    # Deterministic refit certificate for all three final models.
    refits={}
    for dataset,u,y,max_rows in [
      ('silverbox',sb_train.u,sb_train.y,profiles['silverbox']['max_fit_rows']),
      ('cascaded_tanks',ct_train.u,ct_train.y,profiles['cascaded_tanks']['max_fit_rows']),
      ('bouc_wen_control',bfu,bfy,profiles['bouc_wen_control']['max_fit_rows']),
    ]:
      stored=load_model(ROOT/'models'/f'{dataset}_mrk_final.json')
      regenerated=refit_from_model(stored,u,y,max_rows)
      d=model_diff(stored,regenerated)
      refits[dataset]={'max_parameter_abs_difference':d,'exact_within_1e-15':bool(d<=1e-15)}
      all_exact &= d<=1e-15
    out={'status':'PASS' if all_exact else 'FAIL','prediction_replay':records,'final_model_refit':refits}
    (ROOT/'results'/'determinism_certificate.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({'status':out['status'],'prediction_files':len(records),'refits':refits},indent=2))
    raise SystemExit(0 if all_exact else 1)
if __name__=='__main__': main()
