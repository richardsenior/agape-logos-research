#!/usr/bin/env python3
"""Independent symbolic check; does not import the numerical campaign."""
from pathlib import Path
import json
import sympy as s

ROOT=Path(__file__).resolve().parent
x,m,y,z,eps,q,r=s.symbols('x m y z eps q r',real=True)
state=s.Matrix([x,m,y,z])

def outer(u,coef=1):
    a,b,c,d=u
    return s.Matrix([b,a+coef*b,c,d])

def inner(u,coef=1):
    a,b,c,d=u
    return s.Matrix([a,c,d-coef*c,b])

full=inner(outer(state))
T=full.jacobian(state)
assert T==s.Matrix([[0,1,0,0],[0,0,1,0],[0,0,-1,1],[1,1,0,0]])
initial=state+s.Matrix([eps,0,0,0])
mid0=outer(state);mid1=outer(initial)
assert mid1-mid0==s.Matrix([0,eps,0,0])
response=inner(mid1)-inner(mid0)
assert response==s.Matrix([0,0,0,eps])
cut=mid1.copy();cut[1]=mid0[1]
assert inner(cut)==inner(mid0)
transplant=mid0.copy();transplant[1]=mid1[1]
assert inner(transplant)==inner(mid1)
# Reverse private-coordinate perturbation. The receiver reads shared state
# at the next outer microstep, not instantaneously at the previous one.
reverse=s.Matrix([0,0,eps,0])
assert (T*reverse)[0]==0
assert (T**2*reverse)[0]==eps
assert T**6==s.eye(4)
# Direct enumeration with exact integers, beyond the symbolic identities.
import itertools
count=0
for p in itertools.product(range(-2,3),repeat=4):
    u=s.Matrix(p)
    v=u
    for k in range(6):v=inner(outer(v))
    assert v==u
    count+=1
# Coefficient family inherits F3(q)=C3(F2(q) directsum 1) P12 exactly.
f2=s.Matrix([[0,1],[1,q]])
c3=s.Matrix([[0,0,1],[1,0,0],[0,1,0]])
p12=s.Matrix([[0,1,0],[1,0,0],[0,0,1]])
f3=c3*s.diag(f2,1)*p12
assert f3==s.Matrix([[0,0,1],[1,0,0],[q,1,0]])
assert f3.inv()==s.Matrix([[0,1,0],[0,-q,1],[1,0,0]])
Tqr=inner(outer(state,q),r).jacobian(state)
l=s.symbols('lambda')
assert s.expand(Tqr.charpoly(l).as_expr())==l**4+r*l**3-q*l-1
assert s.factor(Tqr.subs(r,q).charpoly(l).as_expr())==(l-1)*(l+1)*(l**2+q*l+1)
summary={'symbolic_mediation':'PASS','symbolic_cut':'PASS','symbolic_transplant':'PASS',
 'symbolic_reverse_latency':'PASS','exact_period':'6','integer_initial_states_verified':count,
 'F3_parameter_inheritance':'PASS','two_parameter_polynomial':'PASS',
 'scope':'New shared-register embedding; no exchange statistics tested.'}
(ROOT/'results'/'independent_exact_validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
