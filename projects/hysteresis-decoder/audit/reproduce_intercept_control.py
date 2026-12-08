from pathlib import Path
import sys, json, types, csv, time
import numpy as np
root=Path(__file__).resolve().parents[1]/'source/v09b'
sys.path.insert(0,str(root))
from src.continuous_dna_model import ContinuousTrajectoryDNAModel,extract_loop_records,extract_cycle_geometries,completed_records_from_geometry
from src.io_utils import normalized_nrmse
requests=json.loads((root/'inputs/REQUEST_INDEX.json').read_text())
rows=[]
for wid in sorted({r['world_id'] for r in requests}):
 with np.load(root/'inputs'/f'{wid}_TRAIN.npz') as d:
  records,_=extract_loop_records(d['time'],d['input_displacement'],d['output_force'])
 model=ContinuousTrajectoryDNAModel(); fit=model.fit(records,len(records))
 offset=np.mean([r.coefficients for r in records],axis=0)
 orig=model.predict_direct_coefficients
 for r in [x for x in requests if x['world_id']==wid]:
  with np.load(root/r['request_path']) as d:
   ti=np.asarray(d['time']); u=np.asarray(d['input_displacement']); y=np.asarray(d['observed_output']); checkpoint=int(d['sample_index'][0]); tail=int(d['training_tail_cycles'][0])
  geometries,_=extract_cycle_geometries(ti,u)
  completed=completed_records_from_geometry(ti,u,y,geometries,maximum_sample=checkpoint,config=model.config)
  context=completed[tail:] if len(completed)>=tail else ()
  with np.load(root/r['target_path']) as t: truth=np.asarray(t['true_output'])
  kwargs=dict(time=ti,input_signal=u,observed_output=y,cycle_geometries=geometries,completed_context=context,sample_index=checkpoint,horizon_seconds=3.0,shuffled_seed=991)
  model.predict_direct_coefficients=orig
  full=model.forecast(**kwargs,mode='full')
  original=model.forecast(**kwargs,mode='no_history')
  model.predict_direct_coefficients=lambda x: orig(x)+offset
  repaired=model.forecast(**kwargs,mode='no_history')
  row={'world_id':wid,'request_id':r['request_id'],'full':normalized_nrmse(truth[full.sample_indices],full.prediction),'no_history_original':normalized_nrmse(truth[original.sample_indices],original.prediction),'no_history_intercept_repaired':normalized_nrmse(truth[repaired.sample_indices],repaired.prediction)}
  saved=np.load(root/'results/blind'/wid/f"{r['request_id']}_PREDICTION.npz")
  row['max_abs_reproduction_error']=float(np.max(np.abs(full.prediction-saved['full_prediction'])))
  rows.append(row)
 print(wid,'done',flush=True)
with open(Path(__file__).resolve().parents[1]/'verification/audit_direct_intercept.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={'count':len(rows),'full_wins_vs_repaired':sum(r['full']<r['no_history_intercept_repaired'] for r in rows),'medians':{k:float(np.median([r[k] for r in rows])) for k in ('full','no_history_original','no_history_intercept_repaired')},'max_abs_reproduction_error':max(r['max_abs_reproduction_error'] for r in rows),'per_world':{wid:{k:float(np.median([r[k] for r in rows if r['world_id']==wid])) for k in ('full','no_history_original','no_history_intercept_repaired')} for wid in sorted({r['world_id'] for r in rows})},'repair_method':'Keep original weights, add training mean target coefficient vector to direct predictor. Because X was centered, this is ridge with unpenalized intercept; no test target used for training.'}
(Path(__file__).resolve().parents[1]/'verification/audit_direct_intercept.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
