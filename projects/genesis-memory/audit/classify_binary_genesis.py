#!/usr/bin/env python3
"""Exhaustive exact search: two visible bits + one central memory bit.

No group multiplication, nonzero cocycle, or matrix realization is supplied.
All 2^9 normalized candidate cocycles are examined. A passing candidate obeys
associativity. Noncommutative survivors are ranked by the number of ordered
visible input pairs that update the memory bit.

This is a conditional classification, not a derivation of these assumptions
from number theory or a physical selection principle.
"""
from itertools import product
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
V=tuple(product((0,1),repeat=2)); O=(0,0); nz=V[1:]
positions=tuple(product(nz,repeat=2)); triples=tuple(product(V,repeat=3))
def add(x,y):return (x[0]^y[0],x[1]^y[1])

def coboundary_equiv_to_original(omega):
    # Invertible relabelling of the two visible bits + change of section.
    source=lambda x,y:x[0]*y[1]
    for coeff in product((0,1),repeat=4):
        a,b,c,d=coeff
        if (a*d-b*c)%2!=1:continue
        def S(x):return ((a*x[0]+b*x[1])%2,(c*x[0]+d*x[1])%2)
        for fvalues in product((0,1),repeat=3):
            f={O:0,**dict(zip(nz,fvalues))}
            if all((omega[x,y]^f[add(x,y)])==(f[x]^f[y]^source(S(x),S(y))) for x,y in product(V,repeat=2)):
                return {'visible_linear_map':[[a,b],[c,d]],'section_function_nonzero_inputs':fvalues}
    return None

accepted=[]; rejected=0
for bits in product((0,1),repeat=9):
    omega={(x,y):0 for x,y in product(V,repeat=2)}; omega.update(dict(zip(positions,bits)))
    if not all((omega[x,y]^omega[add(x,y),z])==(omega[y,z]^omega[x,add(y,z)]) for x,y,z in triples):
        rejected+=1;continue
    noncomm=any(omega[x,y]!=omega[y,x] for x,y in product(V,repeat=2))
    def mult(g,h):
        x,z=g; y,w=h
        return add(x,y),z^w^omega[x,y]
    states=tuple(product(V,(0,1))); identity=(O,0)
    order_profile={}
    for g in states:
        t=identity
        for k in range(1,9):
            t=mult(t,g)
            if t==identity:
                order_profile[k]=order_profile.get(k,0)+1;break
        else:raise AssertionError('No inverse')
    # For groups of order 8, these order profiles distinguish all four cases here.
    kind=('D4_order_8' if order_profile.get(4)==2 else 'Q8') if noncomm else ('C2xC2xC2' if order_profile.get(4,0)==0 else 'C4xC2')
    isomorphism=coboundary_equiv_to_original(omega)
    assert bool(isomorphism)==(kind=='D4_order_8')
    accepted.append({'truth_table':[omega[x,y] for x,y in product(V,repeat=2)],
      'noncommutative':noncomm,'memory_write_pairs':sum(omega.values()),'order_profile':order_profile,'class':kind,
      'isomorphism_to_original_Genesis':isomorphism})
assert len(accepted)==16 and rejected==496
noncomm=[x for x in accepted if x['noncommutative']]
mincost=min(x['memory_write_pairs'] for x in noncomm)
minimal=[x for x in noncomm if x['memory_write_pairs']==mincost]
assert len(noncomm)==8 and len(minimal)==6 and {x['class'] for x in minimal}=={'D4_order_8'}
counts={k:sum(x['class']==k for x in accepted) for k in sorted(set(x['class'] for x in accepted))}
result={'candidate_normalized_rules':512,'associative_rules':16,'rejected_nonassociative':rejected,
 'cocycle_triples_per_rule':64,'noncommutative_rules':8,'class_counts':counts,
 'minimum_memory_writes_per_16_ordered_visible_pairs':mincost,'minimum_rules':len(minimal),
 'unique_minimum_isomorphism_class':'D4_order_8 = UT(3,2)',
 'assumptions':['two independent visible binary relations (V=C2xC2)',
 'one central binary memory coordinate','normalized deterministic extension rule',
 'associative composition','noncommutative order memory','minimize memory-write truth-table support'],
 'candidates':accepted,
 'status':'EXACT_CONDITIONAL_CLASSIFICATION_NOT_PHYSICAL_PROOF'}
(ROOT/'verification'/'binary_classification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='candidates'},indent=2))
