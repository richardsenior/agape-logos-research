import sys, json, time, copy
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]/'source/v029j'
OUT=Path(__file__).resolve().parents[1]/'verification/tomograph'
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT))
from evaluate_blind_challenge import evaluate
from generate_blind_challenge import build_worlds

def score(result,truth):
    pred={p['world_id']:p for p in result['worlds']}
    rows=[]
    for t in truth['worlds']:
        p=pred[t['world_id']]
        rows.append({'id':t['world_id'],'truth':t['truth_class'],'prediction':p['predicted_class'],
                     'class_ok':p['predicted_class']==t['truth_class'],
                     'pair_ok':None if t['matching'] is None else p['matching']==t['matching'],
                     'macro_ok':None if t['macro_groups'] is None else p['macro_groups']==t['macro_groups'],
                     'phase':p['derivative']['phase_abs'],'recurrence':p['derivative']['recurrence_residual'],
                     'balance':p['derivative']['family_balance']})
    return {'class_ok':sum(x['class_ok'] for x in rows),'class_n':len(rows),
            'pair_ok':sum(x['pair_ok'] for x in rows if x['pair_ok'] is not None),
            'pair_n':sum(x['pair_ok'] is not None for x in rows),
            'macro_ok':sum(x['macro_ok'] for x in rows if x['macro_ok'] is not None),
            'macro_n':sum(x['macro_ok'] is not None for x in rows),
            'mean_queries':result['mean_queries_per_world'],'max_queries':result['max_queries_per_world'],
            'errors':[x for x in rows if not x['class_ok'] or x['pair_ok'] is False or x['macro_ok'] is False]}

metadata=json.loads((ROOT/'data/PUBLIC_METADATA.json').read_text())
truth=json.loads((ROOT/'private/TRUTH.json').read_text())
results=[]

def run(name,root,truth,noise,offset):
    t=time.time()
    prediction=evaluate(root,relative_noise=noise,noise_seed_offset=offset,write_outputs=False)
    metrics=score(prediction,truth)
    row={'name':name,'noise':noise,'noise_offset':offset,'seconds':time.time()-t,**metrics}
    results.append(row)
    (OUT/(name+'_predictions.json')).write_text(json.dumps(prediction,ensure_ascii=False))
    (OUT/'audit_results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
    print(json.dumps(row,ensure_ascii=False),flush=True)

for name,noise,offset in [('original',.0025,0)]:
    run(name,ROOT,truth,noise,offset)

def save_worlds(name,baseline,clamps,ids,newtruth,seed):
    dest=OUT/name
    (dest/'private').mkdir(parents=True,exist_ok=True)
    (dest/'data').mkdir(exist_ok=True)
    np.savez_compressed(dest/'private/HIDDEN_BOUNDARY_RESPONSES.npz',baseline=baseline,clamps=clamps,world_ids=np.asarray(ids,dtype='U16'),noise_seed=np.asarray([seed],dtype=np.uint64))
    meta=copy.deepcopy(metadata);meta['world_ids']=ids
    (dest/'data/PUBLIC_METADATA.json').write_text(json.dumps(meta))
    (dest/'private/TRUTH.json').write_text(json.dumps(newtruth))
    return dest

payload=np.load(ROOT/'private/HIDDEN_BOUNDARY_RESPONSES.npz',allow_pickle=False)
perm=np.array([3,0,6,1,7,4,2,5])
inverse=np.argsort(perm)
b=np.take(np.take(payload['baseline'],perm,axis=-2),perm,axis=-1)
c=np.take(np.take(np.take(payload['clamps'],perm,axis=1),perm,axis=-2),perm,axis=-1)
nt=copy.deepcopy(truth)
for w in nt['worlds']:
    if w['matching'] is not None:w['matching']=[list(x) for x in sorted(tuple(sorted(int(inverse[p]) for p in pair)) for pair in w['matching'])]
    if w['macro_groups'] is not None:w['macro_groups']=[list(x) for x in sorted(tuple(sorted(int(inverse[p]) for p in group)) for group in w['macro_groups'])]
ids=[str(x) for x in payload['world_ids']]
dest=save_worlds('port_permutation',b,c,ids,nt,int(payload['noise_seed'][0]))
(dest/'permutation.json').write_text(json.dumps({'new_index_to_old_index':perm.tolist(),'old_index_to_new_index':inverse.tolist()}))
run('port_permutation_noiseless',dest,nt,0,0)
# Reduced packaging check: original + noiseless permutation only.
