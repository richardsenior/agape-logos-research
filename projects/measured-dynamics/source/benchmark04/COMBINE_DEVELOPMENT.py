from pathlib import Path
import json,pandas as pd
ROOT=Path(__file__).resolve().parent
seal=json.loads((ROOT/'config/protocol_seal.json').read_text())
out={'version':'MRK measured external benchmark and residual-chain certification v0.4','protocol_sha256':seal['protocol_sha256'],'official_test_used_for_selection':False,'datasets':{}}
frames=[]
for name in ['silverbox','cascaded_tanks','bouc_wen_control']:
    d=json.loads((ROOT/'results'/f'development_{name}.json').read_text())
    out['datasets'][name]=d['dataset']
    frames.append(pd.read_csv(ROOT/'results'/f'development_candidates_{name}.csv'))
(ROOT/'results'/'development_discovery.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
pd.concat(frames,ignore_index=True).to_csv(ROOT/'results'/'development_candidate_table.csv',index=False)
print({k:v['selected_chain'] for k,v in out['datasets'].items()})
