"""Independent small checks for twin-gate/DNA claims; no RH proof claim.

Run: python audit_twin_claims.py
Dependencies: numpy, scipy, scikit-learn, sympy.
No archived result table is used to generate these outputs.
"""
from pathlib import Path
import json
import math
import time
import numpy as np
import sympy as sp
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent


def sieve(n):
    a = np.ones(n+1, dtype=bool)
    a[:2] = False
    for p in range(2,math.isqrt(n)+1):
        if a[p]: a[p*p::p] = False
    return a


def positive_part(a):
    eig,vec = np.linalg.eigh(a)
    return (vec*np.maximum(eig,0))@vec.T


def sqrt_psd(a):
    eig,vec = np.linalg.eigh(a)
    return (vec*np.sqrt(np.maximum(eig,0)))@vec.T


def main():
    started=time.perf_counter()
    prime=sieve(10_000_030)
    k=np.arange(1,1_000_001,dtype=np.int64)
    left,right=6*k-1,6*k+1
    codes=2*prime[left].astype(np.int8)+prime[right].astype(np.int8)
    counts={format(i,'02b'):int(np.sum(codes==i)) for i in range(4)}
    active_positions=np.flatnonzero(codes)
    skipped=np.diff(np.r_[-1,active_positions])-1
    recovered_positions=np.cumsum(skipped+1)-1
    restored=np.zeros_like(codes)
    restored[recovered_positions]=codes[active_positions]

    # Illustrative per-cell, out-of-range baseline only. The historical AUROC
    # protocol has not yet been recovered; these are NOT matched replications.
    heldout=k>500_000
    activity=(codes>0).astype(np.int8)
    twin=(codes==3).astype(np.int8)
    baseline=[]
    for max_p in (5,7,13,31):
        eligible_l=np.ones(len(k),dtype=bool)
        eligible_r=np.ones(len(k),dtype=bool)
        for p in np.flatnonzero(prime[:max_p+1]):
            if p<5:continue
            eligible_l &= (left%p!=0)|(left==p)
            eligible_r &= (right%p!=0)|(right==p)
        a_score=eligible_l.astype(float)+eligible_r.astype(float)
        t_score=(eligible_l&eligible_r).astype(float)
        baseline.append({'max_small_prime':max_p,
          'activity_auc':float(roc_auc_score(activity[heldout],a_score[heldout])),
          'twin_auc':float(roc_auc_score(twin[heldout],t_score[heldout])),
          'twin_eligible_fraction':float(t_score[heldout].mean())})

    brun=[]
    for n in (100,10000,1000000,10000000):
        p=np.flatnonzero(prime[:n-1]&prime[2:n+1]).astype(float)
        endpoints=np.r_[p,p+2]
        x=1/endpoints
        li2=np.zeros_like(x)
        term=x.copy()
        for j in range(1,41):
            li2 += term/(j*j)
            term *= x
        brun.append({'limit':n,'pairs':len(p),'reciprocal_mass':float(x.sum()),
                     'log_euler_norm_squared':float(li2.sum()),
                     'derivative_norm_squared':float(np.sum(np.log(endpoints)**2/(endpoints-1)))})

    # Fresh reproduction of the single strongest archived intergate failure.
    lo,hi,omega=321618,321708,16.628235040951814
    locations=[];weights=[]
    for n in range(lo+1,hi+1):
        factors=sp.factorint(n)
        if len(factors)==1:
            p=next(iter(factors))
            locations.append(n);weights.append(math.log(p)/n)
    weights=np.array(weights);weights/=weights.sum()
    positions=np.log(np.array(locations)/lo)/math.log(hi/lo)
    atom=np.sum(weights*np.exp(-1j*omega*positions))
    bed=(1-np.exp(-1j*omega))/(1j*omega)
    theta=(bed-atom)/(bed+atom)
    single_failure={'left_centre':lo,'right_centre':hi,'event_locations':locations,
                    'omega':omega,'reflection_modulus':float(abs(theta)),
                    'denominator_modulus':float(abs(bed+atom))}
    # Same failure mechanism with a probability measure unrelated to primes.
    w=3*math.pi
    uniform=(1-np.exp(-1j*w))/(1j*w)
    two_atoms=(np.exp(-1j*w*.49)+np.exp(-1j*w*.51))/2
    generic={'omega':'3*pi','atoms':[.49,.51],'weights':[.5,.5],
             'reflection_modulus':float(abs((uniform-two_atoms)/(uniform+two_atoms)))}

    # Polynomial controls use polynomial coefficients, independently of the
    # archived product-rule implementation.
    xx,yy=np.meshgrid(np.linspace(-4,4,161),np.linspace(.025,2,80))
    z=xx+1j*yy
    polynomial=[]
    for name,roots in [('real',[-3,-1,1,3]),('off_axis',[.7+1.3j,.7-1.3j,-.7+1.3j,-.7-1.3j])]:
        co=np.poly(roots); a=np.polyval(co,z);ap=np.polyval(np.polyder(co),z)
        modulus=np.abs((a-1j*ap)/(a+1j*ap))
        at=np.unravel_index(np.argmax(modulus),modulus.shape)
        polynomial.append({'name':name,'max_modulus':float(modulus[at]),
          'max_at':[float(xx[at]),float(yy[at])],
          'violations':int(np.sum(modulus>1+1e-10))})

    midpoint=[]
    for p in (5,11,23,119):
        m=p+1
        exact_log=math.log1p(-1/(m*m))
        midpoint.append({'endpoints':[p,p+2],
          'both_prime':bool(prime[p] and prime[p+2]),
          'additive_second_difference':p+(p+2)-2*m,
          'log_second_difference':exact_log})

    c1=np.array([[.5]]);c2=np.array([[.5,.4],[0.,.3]])
    defect1=sqrt_psd(np.eye(1)-c1.T@c1)
    defect2=sqrt_psd(np.eye(2)-c2.T@c2)
    nogo={'spectral_positive_part_compression_defect':float(positive_part(np.array([[0.,1.],[1.,0.]]))[0,0]),
          'compatible_contraction_norm':float(np.linalg.norm(c2,2)),
          'defect_port_mismatch':float(np.linalg.norm(defect2[:,0]-np.array([defect1[0,0],0])))}
    output={'new_audit':True,'date':'2026-11-15','six_k_pair_cells':{
      'k_min':1,'k_max':1000000,'left_is_first_bit':True,'counts':counts,
      'retained_nonzero_cells':int(len(active_positions)),
      'gap_recorded_roundtrip_exact':bool(np.array_equal(restored,codes)),
      'caveat':'The symbol stream without recorded gaps loses original arithmetic positions.'},
      'illustrative_sieve_baseline':{'test_k_min':500001,'test_k_max':1000000,
        'training':'none; deterministic small-prime divisibility only',
        'activity_target':'at least one prime at 6k-1/6k+1',
        'twin_target':'both endpoints prime',
        'historical_auc_protocol_matched':False,'results':baseline},
      'brun_layers':brun,'fresh_one_cell_passivity_failure':single_failure,
      'generic_nonprime_same_mass_failure':generic,'polynomial_controls':polynomial,
      'midpoint_controls':midpoint,'v031l_small_exact_countermodels':nogo,
      'elapsed_seconds':time.perf_counter()-started}
    (ROOT/'independent_results.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(output,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
