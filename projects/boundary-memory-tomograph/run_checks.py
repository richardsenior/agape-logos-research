from _verification import *

def check():
    command(['audit/reproduce_port_permutation.py'],'port_permutation',timeout=170)
    rows=read(OUT/'tomograph/audit_results.json')
    original=next(x for x in rows if x['name']=='original')
    permuted=next(x for x in rows if x['name']=='port_permutation_noiseless')
    assert original['class_ok']==31 and permuted['class_ok']==10
    assert all(x['pair_ok']==27 and x['macro_ok']==27 for x in rows)
    return {'experiments':rows,'known_limitation_confirmed':True,'scope':'Sukces źródłowy i kontrprzykład po samej permutacji portów. Ten PASS oznacza odtworzenie także porażki klasyfikatora, a nie jego niezmienniczość.'}

if __name__=='__main__':finish(check)
