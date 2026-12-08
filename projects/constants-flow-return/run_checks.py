from _verification import *

def check():
    command(['audit/audit_v025B_controls.py','--source','source/pointed25b','--output','verification/pointed_controls.json'],'pointed_controls')
    command(['audit/constants_mathematical_controls.py'],'mathematical_controls')
    pointed=read(OUT/'pointed_controls.json'); mathematical=read(OUT/'constants_mathematical_controls.json')
    assert pointed['flow_intervention']['return_unchanged'] and pointed['flow_intervention']['lift_unchanged']
    assert pointed['trigonometric_replay'][-1]['max_component_error']<1e-7
    assert abs(pointed['positive_integer_memory_enumeration']['minimum_perron_root']-(1+5**.5)/2)<1e-12
    assert mathematical['geometry_assumptions']['metric_invariance_error']==0
    assert mathematical['v025b_ring_is_commutative']['max_commutator_norm']==0
    return {'pointed':pointed,'mathematical':mathematical,'scope':'Świeże kontrole 25B i 26A, w tym zegar, niezależność FLOW i RETURN/LIFT, algebra i trygonometria. Pełne gate 25C/D/F są dołączone, lecz ten entrypoint ich nie uruchamia.'}

if __name__=='__main__':finish(check)
