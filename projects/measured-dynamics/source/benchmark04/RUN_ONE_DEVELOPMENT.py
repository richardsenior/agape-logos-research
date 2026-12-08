from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from RUN_DEVELOPMENT_DISCOVERY import load_config, protocol_for, summarize_discovery, model_spec
from src.benchmark_data import silverbox_development,cascaded_tanks_development,write_manifests
from src.bouc_wen_control import development_and_test
from src.mrk_v04 import discover_chain,make_windows,tune_current


def main(name:str):
    cfg=load_config(); profiles=cfg['development_splits']; write_manifests()
    if name=='silverbox':
        profile=profiles[name]; train,val=silverbox_development(profile['train_fraction_of_official_train_val'])
    elif name=='cascaded_tanks':
        profile=profiles[name]; train,val=cascaded_tanks_development(profile['train_fraction_of_official_train_val'])
    elif name=='bouc_wen_control':
        profile=profiles[name]; train,val,_=development_and_test()
    else: raise ValueError(name)
    protocol=protocol_for(cfg,profile)
    windows=make_windows(len(val.u),profile['validation_window_length'],profile['validation_window_count'],protocol['n_init'])
    result=discover_chain(train.u,train.y,val.u,val.y,protocol,windows)
    summary,rows=summarize_discovery(name,result)
    port=tune_current(train.u,train.y,val.u,val.y,('PORT',),protocol,windows)
    if name=='silverbox': ablated_ops=('PORT',)
    elif name=='cascaded_tanks': ablated_ops=tuple(op for op in result['ops'] if op!='BRANCH')
    else: ablated_ops=tuple(op for op in result['ops'] if op!='CYCLE')
    abl=tune_current(train.u,train.y,val.u,val.y,ablated_ops,protocol,windows)
    summary['port_only_baseline']={'validation_median_nrmse':port['score'],'model':model_spec(port['model'])}
    summary['mechanism_ablation']={'ops':list(ablated_ops),'validation_median_nrmse':abl['score'],'model':model_spec(abl['model'])}
    summary['windows']=windows
    out={'version':cfg['version'],'protocol_sha256':json.loads((ROOT/'config/protocol_seal.json').read_text())['protocol_sha256'],'official_test_used_for_selection':False,'dataset':summary}
    (ROOT/'results'/f'development_{name}.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    pd.DataFrame(rows).to_csv(ROOT/'results'/f'development_candidates_{name}.csv',index=False)
    print(json.dumps({'dataset':name,'chain':summary['selected_chain'],'validation_nrmse':summary['validation_median_nrmse'],'port_only':summary['port_only_baseline']['validation_median_nrmse'],'ablation':summary['mechanism_ablation']['validation_median_nrmse']},indent=2),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('dataset',choices=['silverbox','cascaded_tanks','bouc_wen_control']); args=ap.parse_args(); main(args.dataset)
