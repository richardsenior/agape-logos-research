from _verification import *

def check():
    command(['audit/classify_binary_genesis.py'],'binary_classification')
    binary=read(OUT/'binary_classification.json')
    assert binary['candidate_normalized_rules']==512 and binary['associative_rules']==16
    assert binary['noncommutative_rules']==8 and binary['minimum_rules']==6
    exact=native('shared',['validate_exact.py'],'shared_exact',['results/independent_exact_validation.json'])
    assert exact['outputs']['results/independent_exact_validation.json']['integer_initial_states_verified']==625
    return {'binary':{k:v for k,v in binary.items() if k!='candidates'},'shared_register_exact':exact,'scope':'Pełna enumeracja512 oraz dokładne testy mediacji, cięcia, transplantacji, opóźnienia i 625 stanów. Nie powtórzono pełnej kampanii run_shared_response.py.'}

if __name__=='__main__':finish(check)
