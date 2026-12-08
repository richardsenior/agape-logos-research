"""Fresh induction test and explicitly expected known composition failures."""
from fractions import Fraction as Q
import json, random, sys, time
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT/'runs';ROOT.mkdir(exist_ok=True)
sys.path.insert(0,str(PROJECT/'source/v025l'))
from mrk_core.operadic_grammar import (PolynomialLaw, GrammarRegistry, compose_laws, CompilerND, ExactAffineND, PairSample, infer_modifier)


def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def operad_controls():
    f=PolynomialLaw.create(2,{(1,1):Q(1,3)})
    g=PolynomialLaw.create(1,{(2,):Q(1,2)})
    identity=PolynomialLaw.identity()
    point=[Q(2),Q(3)]
    left_slot_identity=compose_laws(f,0,identity)
    last_slot=compose_laws(f,1,g)
    first_slot=compose_laws(f,0,g)
    composition_cases=[]
    outers=[identity,g,f,PolynomialLaw.create(2,{(1,0):Q(1),(0,1):Q(2)})]
    inners=[identity,g,f]
    for oi,outer in enumerate(outers):
        for ii,inner in enumerate(inners):
            for slot in range(outer.arity):
                values=[Q(k+2) for k in range(outer.arity+inner.arity-1)]
                composed=compose_laws(outer,slot,inner)
                expected=outer.evaluate(values[:slot]+[inner.evaluate(values[slot:slot+inner.arity])]+values[slot+inner.arity:])
                actual=composed.evaluate(values)
                composition_cases.append({'outer':oi,'inner':ii,'slot':slot,
                                          'expected':str(expected),'actual':str(actual),'matches':expected==actual})
    registry=GrammarRegistry()
    doubling=PolynomialLaw.create(1,{(1,):Q(2)})
    registry.register(doubling,layer_index=1,scope_digest='fresh_audit')
    eight=PolynomialLaw.create(1,{(1,):Q(8)})
    composed_three=compose_laws(doubling,0,compose_laws(doubling,0,doubling))
    explanation,_=registry.explain_from_existing(eight)
    registered=registry.register(eight,layer_index=2,scope_digest='fresh_audit')
    return {
        'reported_last_slot_case_correct':last_slot.polynomial=={(1,2):Q(1,6)},
        'right_identity_first_slot':{
            'expected':'f(x,y)=xy/3','package_result':left_slot_identity.to_dict(),
            'expected_at_2_3':str(f.evaluate(point)), 'actual_at_2_3':str(left_slot_identity.evaluate(point)),
        },
        'first_slot_square':{'expected':'x^2*y/6','package_result':first_slot.to_dict()},
        'direct_composition_cases':composition_cases,
        'direct_composition_passes':sum(r['matches'] for r in composition_cases),
        'direct_composition_total':len(composition_cases),
        'bounded_reuse_search':{
            'stored_primitive':'2*x','target':'8*x','exact_threefold_composition_verified':composed_three.polynomial==eight.polynomial,
            'explanation_found':explanation is not None,'registered_as':registered.expression.kind,
            'degree':eight.degree,'arity':eight.arity,'term_count':eight.term_count,
        },
    }

def fresh_polynomial_inference():
    affine=ExactAffineND.create('A','B',[[1,1,0],[0,1,1],[1,0,1]],[1,2,3])
    compiler=CompilerND.from_affine(affine)
    rng=random.Random(20261115)
    sources=[]
    while len(sources)<22:
        row=tuple(Q(rng.randint(-15,19)) for _ in range(3))
        if row not in sources: sources.append(row)
    def target(x):
        v=list(affine.apply(x));v[0]+=Q(3,7)*v[1]**2;return tuple(v)
    rows=[PairSample(f'fresh_{i}',x,target(x)) for i,x in enumerate(sources)]
    start=time.monotonic()
    result=infer_modifier(compiler,GrammarRegistry(),training_pairs=rows[:8],holdout_pairs=rows[8:10],
                          overlap_pairs=[],layer_index=1,scope_event_ids=[r.event_id for r in rows[:10]],
                          maximum_arity=2,maximum_degree=3,maximum_terms=1)
    candidate=result.get('candidate')
    external=rows[10:]
    out={'status':result['status'],'training_count':8,'selection_validation_count':2,
         'independent_test_count':len(external),'external_test_points_used_in_inference':False,
         'candidate_count':result['candidate_count'],'minimal_candidate_count':result['minimal_candidate_count'],
         'elapsed_seconds':time.monotonic()-start,
         'truth':'affine(x), then y0 += (3/7)*y1^2; new seed and coefficient',
         'scope':'Exact rational synthetic map in the declared bounded meta-grammar.'}
    if candidate is not None:
        out.update({'candidate':candidate.to_dict(),
                    'independent_test_exact':sum(candidate.compiler.apply(r.source)==r.target for r in external),
                    'independent_roundtrips_exact':sum(candidate.compiler.inverse_apply(candidate.compiler.apply(r.source))==r.source for r in external)})
    return out

if __name__=='__main__':
    induction=fresh_polynomial_inference();composition=operad_controls()
    checks={'new_rule_induced':induction['status']=='UNIQUE_ENDOGENOUS_MODIFIER',
            '12_new_points':induction['independent_test_exact']==12,
            '12_roundtrips':induction['independent_roundtrips_exact']==12,
            'known_composition_bug_reproduced':composition['direct_composition_passes']==12 and composition['direct_composition_total']==18,
            'known_search_budget_limit_reproduced':composition['bounded_reuse_search']['registered_as']=='PRIMITIVE_BORN'}
    result={'checks':checks,'induction':induction,'composition':composition,
      'status':'POSITIVE_INDUCTION_WITH_KNOWN_COMPOSITION_BUG',
      'scope':'A successful audit run confirms both working induction and the documented bug; it does not certify every operad axiom.'}
    dump(ROOT/'quick_check.json',result)
    print(json.dumps({'all_audit_checks':all(checks.values()),'independent_points':induction['independent_test_exact'],'known_composition_failures':18-composition['direct_composition_passes']}))
    raise SystemExit(0 if all(checks.values()) else 1)
