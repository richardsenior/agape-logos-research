from _verification import *

def check():
    import numpy as np
    pkg=ROOT/'source/v026d';sys.path.insert(0,str(pkg/'src'))
    from core import load_protocol,load_source,make_anonymous_split,build_physical_views,independently_permuted_view_indices,pairwise_identity_evaluation,sha256_file
    protocol=load_protocol(pkg/'config/frozen_protocol.json')
    freeze=read(pkg/'outputs/stage_a/model_freeze.json')
    assert sha256_file(pkg/'config/frozen_protocol.json')==freeze['protocol_sha256']
    df=load_source(pkg/protocol['source']['file'],protocol)
    split=make_anonymous_split(len(df),protocol)
    fit=np.concatenate([np.asarray(split['development'],dtype=int),np.asarray(split['validation'],dtype=int)])
    holdout=np.asarray(split['holdout'],dtype=int)
    bundle=build_physical_views(df,fit)
    permuted=independently_permuted_view_indices(holdout,protocol['anonymous_split']['holdout_view_permutation_seeds'])
    table,_,_,_=pairwise_identity_evaluation(bundle.views,fit,permuted,split['anonymous_ids'],freeze['selected_alpha'],freeze['selected_gamma'])
    assert np.allclose(table['reciprocal_accuracy'],[.65,.70,.55],rtol=0,atol=1e-12)
    assert np.allclose(table['forward_accuracy'],[.65,.45,.45],rtol=0,atol=1e-12)
    table.to_csv(OUT/'holdout_pairwise_identity.csv',index=False)
    return {'records':len(df),'fit_records':len(fit),'holdout_records':len(holdout),'selected_alpha':freeze['selected_alpha'],'selected_gamma':freeze['selected_gamma'],'pair_metrics':table.to_dict(orient='records'),'scope':'Ponowny fit dekoderów przy zamrożonych hiperparametrach i końcowy holdout. Selekcja hiperparametrów, shuffle i shell audit nie były ponawiane.'}

if __name__=='__main__':finish(check)
