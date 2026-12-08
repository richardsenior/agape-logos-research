from _verification import *

def check():
    pkg=ROOT/'source/c9';sys.path.insert(0,str(pkg/'src'))
    from agape_chemistry_c9 import load_source,run_frozen_shape_holdout
    source=load_source(pkg/'data/sources/s66x8_2022_selected_new_molecules.json')
    config=read(pkg/'configs/k124_c9_s66x8_holdout.json')
    result=run_frozen_shape_holdout(source,config,OUT/'holdout')
    summary=result['summary']
    assert summary['system_count']==13 and summary['new_or_stress_holdout_count']==12 and summary['hbond_holdout_count']==5
    assert abs(summary['hbond_mean_relative_mae']-.018928584850)<1e-10
    assert abs(summary['overall_mean_relative_mae']-.142202884532)<1e-10
    assert summary['water_anchor_self_mae']<1e-12
    assert max(x['relative_mae_holdout'] for x in result['records'])>.5
    return {'computed_metrics':summary,'gate_string_not_used_as_acceptance':True,'scope':'Pełne ponowne obliczenie małego C9 z referencji S66x8, wraz z negatywnymi układami. Energia równowagi celu jest wejściem.'}

if __name__=='__main__':finish(check)
