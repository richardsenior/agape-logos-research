"""Małe kontrole granic analogii: faza, brzeg lokalny/globalny, defekt 6k.

Nie jest to symulacja półprzewodnika ani implementacja modelu MRK.
To niezależne sprawdzenie konsekwencji prostych wzorów z rozmów.
Uruchomienie: python root_controls.py --output root_controls_results.json
Wyłącznie biblioteka standardowa Pythona.
"""
import argparse
import cmath
import json
import math
from pathlib import Path


def sieve(limit):
    prime = bytearray(b'\x01')*(limit+1)
    prime[0:2] = b'\x00\x00'
    for p in range(2,math.isqrt(limit)+1):
        if prime[p]:
            prime[p*p::p] = b'\x00'*((limit-p*p)//p+1)
    return prime


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,default=Path('root_controls_results.json'))
    args=ap.parse_args()
    rows=[]
    for a,b,label in [(5,7,'twin'),(29,31,'twin'),(101,103,'twin'),(25,27,'both_composite'),(119,121,'both_composite')]:
        delta=math.log1p((b-a)/a)
        t_star=math.pi/delta
        direct=lambda t:abs(cmath.exp(1j*t*math.log(a))-cmath.exp(1j*t*math.log(b)))
        rows.append({'pair':[a,b],'type':label,'log_gap':delta,'difference_at_t_1':direct(1.0),
                     'frequency_of_maximum':t_star,'difference_at_maximum':direct(t_star),
                     'same_closed_formula_for_all_pairs':2*abs(math.sin(delta/2))})
    n=100000
    prime=sieve(6*n+1)
    full=[];twin=[];non_twin=[]
    for k in range(1,n+1):
        eta=-0.5*math.log1p(-1/(36*k*k))
        full.append(eta)
        (twin if prime[6*k-1] and prime[6*k+1] else non_twin).append(eta)
    target=0.5*math.log(math.pi/3)
    # For k>N: -log(1-x) <= x/(1-x); sum k^-2 <= 1/N.
    tail_bound=1/(72*n*(1-1/(36*(n+1)**2)))
    pairs=[]
    for a in [0,1]:
        for b in [0,1]:
            common=a+b;difference=b-a
            pairs.append({'bits':[a,b],'common':common,'difference':difference,
                          'recovered':[(common-difference)//2,(common+difference)//2]})
    output={
        'audit_date_local':'2026-11-16','timezone':'Europe/Warsaw',
        'scope':'Independent mathematical controls; not a semiconductor simulation and not a full MRK gate rerun.',
        'log_phase_difference':{
            'formula':'|a^(it)-b^(it)|=2*|sin(t*log(b/a)/2)|',
            'conclusion':'Suppression for fixed t and small relative gap is real; not uniform in t and not specific to primes.',
            'rows':rows},
        'local_positive_global_negative':{
            'matrix':[[1,-0.75,-0.75],[-0.75,1,-0.75],[-0.75,-0.75,1]],
            'each_2x2_principal_eigenvalues':[0.25,1.75],
            'full_eigenvalues':[-0.5,1.75,1.75],
            'quadratic_form_at_ones':-1.5,
            'conclusion':'Positive pairwise blocks do not imply global positive semidefiniteness.'},
        'six_k_midpoint_defect':{
            'definition':'eta(k)=log(6k)-0.5*log((6k-1)*(6k+1))=-0.5*log(1-1/(36k^2))',
            'full_exact_sum':'0.5*log(pi/3), from the classical Euler sine product',
            'n':n,'full_partial_sum':math.fsum(full),'full_exact_numeric':target,
            'full_tail':target-math.fsum(full),'proven_tail_upper_bound':tail_bound,
            'tail_within_bound':0<target-math.fsum(full)<tail_bound,
            'twin_pair_count':len(twin),'twin_restricted_partial_sum':math.fsum(twin),
            'non_twin_partial_sum':math.fsum(non_twin),
            'conclusion':'The closed form uses ALL cells 6k, including non-twins; it is not a twin-prime-only result.'},
        'two_port_reversible_coordinates':pairs,
        'erasing_silence_collision':{
            'first':['11','00','01'],'second':['11','01','00'],
            'active_word_for_both':['11','01'],
            'conclusion':'Removing 00 without gap lengths and boundary information is not invertible.'},
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(output,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
