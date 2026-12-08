from _verification import *

def check():
    command(['audit/reproduce_intercept_control.py'],'intercept_control',timeout=170)
    result=read(OUT/'audit_direct_intercept.json')
    assert result['count']==60 and result['max_abs_reproduction_error']<1e-10
    assert result['medians']['full']<result['medians']['no_history_intercept_repaired']<result['medians']['no_history_original']
    return {'fresh_forecasts_and_training_only_intercept_control':result,'scope':'Ponowne uczenie na pięciu syntetycznych treningach i 60 prognoz. Poprawka baseline jest jawna; nie zmienia źródłowego modelu full.'}

if __name__=='__main__':finish(check)
