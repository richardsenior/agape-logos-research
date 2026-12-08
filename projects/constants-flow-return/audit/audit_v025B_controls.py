"""Dodatkowe kontrole Pointed 3+1 v0.25B; źródła modelu bez zmian.

Uruchomienie: python audit_v025B_controls.py --source PATH --output PATH
Stałe i funkcje math są wyłącznie referencją audytora.
"""
from pathlib import Path
import argparse
import dataclasses
import importlib
import itertools
import json
import math
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path('v025B_new_controls.json'))
    args = parser.parse_args()
    sys.path.insert(0, str(args.source.resolve()))
    ring = importlib.import_module('mrk_core.ring')
    experiment = importlib.import_module('mrk_core.experiment')
    scale = importlib.import_module('mrk_core.scale')
    observer_module = importlib.import_module('mrk_core.return_observer')

    selected = scale.select_minimal_law(scale.enumerate_two_slot_laws(8))
    base = dataclasses.asdict(experiment.resolution_row(8, selected))
    saved = experiment.scalar_compound
    try:
        experiment.scalar_compound = lambda count: 1.0
        changed = dataclasses.asdict(experiment.resolution_row(8, selected))
    finally:
        experiment.scalar_compound = saved
    changed_fields = [key for key in base if base[key] != changed[key]]

    trig_rows = []
    for level in [5, 8, 11, 13]:
        n = 2**level
        update = ring.cayley_step(1.0/n)
        errors = []
        norms = []
        for index in range(257):
            steps = index*n//32
            t = steps/n
            pair = ring.power(update, steps)
            errors.append(max(abs(pair.x-math.cos(t)), abs(pair.y-math.sin(t))))
            norms.append(abs(pair.norm_sq()-1.0))
        trig_rows.append({'level':level,'step':1.0/n,'points':257,'time_range':[0.0,8.0],
                          'max_component_error':max(errors),'max_norm_sq_error':max(norms)})

    clock_rows = []
    dt = 1.0/2048
    for rate in [0.5, 1.0, 2.0]:
        obs = observer_module.ReturnObserver(dt)
        obs.update = ring.cayley_step(rate*dt)
        last = obs.run_until_closures(3)[-1]
        half_period = last.position/last.winding/2
        clock_rows.append({'rate':rate,'half_period':half_period,
                           'rate_times_half_period':rate*half_period,
                           'normalized_error_vs_pi':abs(rate*half_period-math.pi),
                           'closure_count':len(obs.closures),
                           'lift_ratio_after_three_closures':scale.ratio_rows(selected, len(obs.closures))[-1]['ratio']})

    # Exhaustive widening of the 2x2 integer class. Primitive iff b,c>0 and a+d>0.
    primitive=[]
    for a,b,c,d in itertools.product(range(9), repeat=4):
        if b>0 and c>0 and a+d>0:
            rho=(a+d+math.sqrt((a-d)**2+4*b*c))/2
            primitive.append((rho,[[a,b],[c,d]]))
    minimum=min(row[0] for row in primitive)
    minimizers=[row[1] for row in primitive if abs(row[0]-minimum)<1e-14]

    doubled=scale.TwoSlotLaw(1,2)
    reached=doubled.step(5,3)
    inverse=doubled.inverse_step(*reached)
    result={
        'scope':'Additional controls on the original Pointed 3+1 v0.25B core; no source edits.',
        'flow_intervention':{
            'level':8,'original_flow':base['flow_value'],'replaced_flow':changed['flow_value'],
            'changed_fields':changed_fields,
            'return_unchanged':base['closure_position']==changed['closure_position'],
            'lift_unchanged':base['scale_ratio']==changed['scale_ratio'],
            'interpretation':'Scalar FLOW readout does not drive RETURN or LIFT in resolution_row. This does not remove event-count gating from RETURN to LIFT.'},
        'trigonometric_replay':trig_rows,
        'clock_normalization':clock_rows,
        'positive_integer_memory_enumeration':{
            'coefficient_range':[0,8],'all_matrices':9**4,'primitive_count':len(primitive),
            'minimum_perron_root':minimum,'minimizers':minimizers,
            'proof_boundary':'The all-integer claim follows from the separate elementary monotonicity argument; enumeration is finite only.'},
        'readback_distinction':{
            'matrix':doubled.matrix(),'determinant':doubled.determinant(),
            'original':[5,3],'reached':list(reached),'inverse':[str(x) for x in inverse],
            'interpretation':'Determinant magnitude 2 blocks an automorphism of the entire integer lattice, but exact inverse is possible on reachable states.'},
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
