"""New targeted controls; core v0.24B source is unchanged."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT/'runs'
ROOT.mkdir(exist_ok=True)
P24=PROJECT/'source/v024b'
sys.path.insert(0,str(P24))
from src.adapter_compiler import compile_adapter, CompilerError
from src.bisimulation import exact_blind_bisimulation, minimize_machine
from src.runtime_adapters import FiniteCompiledAdapter
from src.interpreter import RILInterpreter, TypeBlockedError
from src.ril_types import Instruction, Primitive


def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def finite_spec(machine,identifier):
    return {
        'schema_version':'MRK-RIL-ADAPTER-SOURCE-1.0', 'adapter_id':identifier,
        'pillar':'INDEPENDENT_AUDIT', 'kind':'finite_machine',
        'evidence_level':'SYNTHETIC', 'claims_boundary':'Fresh finite-state compiler check, no physical claim.',
        'core_primitives':['ROUTE','WRITE','RECHART'], 'requests_extend':False,
        'machine':machine, 'allow_action_permutation':True,
    }

def ril_controls():
    scratch=ROOT/'control_inputs'
    scratch.mkdir(exist_ok=True)
    schema=P24/'spec/adapter_source.schema.json'
    states=[f's{i}' for i in range(5)]
    machine={
        'states':states,'actions':['forward','backward'],'initial_state':'s0',
        'outputs':{s:int(i==0) for i,s in enumerate(states)},
        'transitions':{a:{s:states[(i+delta)%5] for i,s in enumerate(states)}
                       for a,delta in [('forward',1),('backward',-1)]},
    }
    spec=finite_spec(machine,'fresh_cycle_5')
    dump(scratch/'cycle5.json',spec)
    compiled,receipt=compile_adapter(scratch,scratch/'cycle5.json',schema)
    adapter=FiniteCompiledAdapter(compiled)
    words_checked=0
    for length in range(6):
        for word in product(machine['actions'],repeat=length):
            runtime=RILInterpreter(adapter,adapter.state())
            expected='s0'
            for action in word:
                symbol=adapter.instruction_symbol(action,expected)
                runtime.execute(Instruction(Primitive.ROUTE,symbol))
                expected=machine['transitions'][action][expected]
            assert runtime.observe('state')==expected
            words_checked+=1
    runtime=RILInterpreter(adapter,adapter.state())
    runtime.execute(Instruction(Primitive.ROUTE,'forward__AT__s0'))
    wrong_type_blocked=False
    try:
        runtime.execute(Instruction(Primitive.ROUTE,'forward__AT__s0'))
    except TypeBlockedError:
        wrong_type_blocked=True
    before=runtime.observe('output')
    runtime.execute(Instruction(Primitive.RECHART,'RENAME_VIEW',{'chart':'audit_view'}))
    rechart_preserves=before==runtime.observe('output')

    permutation=['z8','z3','z9','z1','z7']
    state_map=dict(zip(states,permutation))
    action_map={'forward':'opaque_B','backward':'opaque_A'}
    target={
        'states':list(reversed(permutation)), 'actions':['opaque_A','opaque_B'],
        'initial_state':state_map['s0'],
        'outputs':{state_map[s]:v for s,v in machine['outputs'].items()},
        'transitions':{action_map[a]:{state_map[s]:state_map[t] for s,t in table.items()}
                       for a,table in machine['transitions'].items()},
    }
    positive=exact_blind_bisimulation(machine,target,disclose_mapping=True)
    damaged=deepcopy(target)
    damaged['transitions']['opaque_B'][state_map['s2']]=state_map['s2']
    negative=exact_blind_bisimulation(machine,damaged)

    one={'states':['a'],'actions':['step'],'initial_state':'a',
         'outputs':{'a':0},'transitions':{'step':{'a':'a'}}}
    two={'states':['b','c'],'actions':['step'],'initial_state':'b',
         'outputs':{'b':0,'c':0},'transitions':{'step':{'b':'c','c':'b'}}}
    general_bisimulation_boundary={
        'description':'Both machines output 0 for every legal word; relation {(a,b),(a,c)} is a bisimulation.',
        'source_minimal_classes':minimize_machine(one)['minimal_class_count'],
        'target_minimal_classes':minimize_machine(two)['minimal_class_count'],
        'package_verdict':exact_blind_bisimulation(one,two),
    }

    frame=pd.DataFrame({'x':np.arange(12,dtype=float),'y':np.arange(12,dtype=float)**2,
                        'target':np.arange(12)%2})
    frame.to_csv(scratch/'fresh_stream.csv',index=False)
    stream={
        'schema_version':'MRK-RIL-ADAPTER-SOURCE-1.0','adapter_id':'fresh_stream',
        'pillar':'INDEPENDENT_AUDIT','kind':'relational_stream','evidence_level':'SYNTHETIC',
        'claims_boundary':'Calibration isolation test.',
        'core_primitives':['ROUTE','WRITE','RECHART'],'requests_extend':False,
        'source':{'path':'fresh_stream.csv','loader':'csv'},
        'coordinates':[{'op':'column','name':'x'},{'op':'column','name':'y'}],
        'coordinate_names':['x','y'],'calibration':{'center':'median','scale':'mad'},
        'split':{'mode':'rows','calibration':[0,4],'development':[4,8],'holdout':[8,12]},
        'sequence':{'group_column':None,'order_column':None},'forbidden_columns':['target'],
    }
    dump(scratch/'fresh_stream.json',stream)
    first,first_receipt=compile_adapter(scratch,scratch/'fresh_stream.json',schema)
    frame.loc[8:,['x','y']]=[[10**8,-10**8]]*4
    frame.to_csv(scratch/'fresh_stream.csv',index=False)
    second,second_receipt=compile_adapter(scratch,scratch/'fresh_stream.json',schema)
    trap=deepcopy(stream)
    trap['coordinates'][0]={'op':'column','name':'target'}
    dump(scratch/'target_trap.json',trap)
    target_blocked=False
    try:
        compile_adapter(scratch,scratch/'target_trap.json',schema)
    except CompilerError:
        target_blocked=True
    return {
        'new_cycle_length':5,'fresh_words_executed':words_checked,'all_words_match':True,
        'wrong_source_port_blocked':wrong_type_blocked,'rechart_preserved_output':rechart_preserves,
        'fresh_hidden_relabel':positive,'single_edge_corruption':negative,
        'calibration_unchanged_after_holdout_mutation':first['calibration']==second['calibration'],
        'source_hash_changed_as_expected':first_receipt.source_data_sha256!=second_receipt.source_data_sha256,
        'declared_target_column_blocked':target_blocked,
        'general_bisimulation_boundary':general_bisimulation_boundary,
    }

if __name__=='__main__':
    r=ril_controls()
    checks={
      '63_words':r['fresh_words_executed']==63 and r['all_words_match'],
      'wrong_port_blocked':r['wrong_source_port_blocked'],
      'rechart':r['rechart_preserved_output'],
      'relabel':r['fresh_hidden_relabel']['pass'],
      'edge_damage_rejected':not r['single_edge_corruption']['pass'],
      'calibration_isolated':r['calibration_unchanged_after_holdout_mutation'],
      'target_blocked':r['declared_target_column_blocked'],
      'documented_bisimulation_limit_reproduced':not r['general_bisimulation_boundary']['package_verdict']['pass'],
    }
    result={'checks':checks,'details':r,'scope':'Fresh finite-state and calibration checks; NOT a physical transfer claim.'}
    dump(ROOT/'quick_check.json',result)
    print(json.dumps({'all_checks':all(checks.values()),'words':r['fresh_words_executed']}))
    raise SystemExit(0 if all(checks.values()) else 1)
