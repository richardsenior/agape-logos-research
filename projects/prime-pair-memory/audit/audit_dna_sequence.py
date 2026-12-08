"""Independent controls for the rules described in conversations, not a rerun
of unavailable historical scripts. Run: python audit_dna_sequence.py
Requires numpy and scikit-learn. Source data is an independently generated sieve.
"""
from pathlib import Path
import json
import time
import numpy as np
from sklearn.metrics import roc_auc_score
from audit_twin_claims import sieve

HERE = Path(__file__).resolve().parent


def statistics(codes):
    n = len(codes)
    counts = np.bincount(codes, minlength=4)
    active = codes[codes != 0]
    if not len(active):
        return dict(n=n, counts=counts.tolist(), active_fraction=0.0,
                    twin_given_active=None, true_seam=None,
                    independent_seam=None, seam_delta=None)
    left = (active >> 1).astype(bool)
    right = (active & 1).astype(bool)
    seam = np.mean(right[:-1] != left[1:]) if len(active) > 1 else None
    left_p, right_p = left.mean(), right.mean()
    null = right_p * (1-left_p) + (1-right_p) * left_p
    return dict(n=n, counts=counts.tolist(), active_fraction=float(len(active)/n),
                twin_given_active=float(np.mean(active==3)),
                true_seam=float(seam) if seam is not None else None,
                independent_seam=float(null),
                seam_delta=float(seam-null) if seam is not None else None)


def cascade(codes, mode='orient', layers=6):
    out=[]
    for layer in range(layers):
        if not len(codes): break
        out.append(dict(layer=layer, **statistics(codes)))
        active=codes[codes != 0]
        j=np.arange(1, (len(active)-1)//6+1)
        # One-based positions 6*j-1 and 6*j+1, explicitly as in user16.03.
        if mode=='orient':
            l=(active[6*j-2]>>1)&1
            r=active[6*j]&1
        else:
            l=active[6*j-2]==3
            r=active[6*j]==3
        codes=2*l.astype(np.int8)+r.astype(np.int8)
    return out


def main():
    start=time.perf_counter()
    k=np.arange(1,3_000_001)
    primes=sieve(int(6*k[-1]+1))
    codes=2*primes[6*k-1].astype(np.int8)+primes[6*k+1].astype(np.int8)
    actual=cascade(codes)
    actual_twin=cascade(codes,'twin_only')
    controls=[]
    for seed in range(20):
        shuffled=np.random.default_rng(seed).permutation(codes)
        controls.append({'seed':seed,'orient':cascade(shuffled),
                         'twin_only':cascade(shuffled,'twin_only')})
    aggregate=[]
    for layer in range(6):
        vals=np.array([x['orient'][layer]['twin_given_active'] for x in controls
                       if len(x['orient'])>layer])
        nvals=np.array([x['orient'][layer]['n'] for x in controls
                       if len(x['orient'])>layer])
        aggregate.append({'layer':layer,'null_n_min':int(min(nvals)),
          'null_n_max':int(max(nvals)), 'null_twin_fraction_mean':float(vals.mean()),
          'null_twin_fraction_min':float(vals.min()),
          'null_twin_fraction_max':float(vals.max()),
          'true_twin_fraction':actual[layer]['twin_given_active']})

    # Exact independent-row null, starting from the real layer0 symbol
    # distribution; conditional marginals, not an assumed initial independence.
    count=np.array(actual[0]['counts'],float)
    left=(count[2]+count[3])/sum(count[1:])
    right=(count[1]+count[3])/sum(count[1:])
    theoretical=[]
    for layer in range(1,6):
        active=left+right-left*right
        theoretical.append({'layer':layer,'left_marginal':left,'right_marginal':right,
                            'active_probability':active,
                            'twin_given_active':left*right/active})
        left,right=left/active,right/active

    first=codes[:1_000_000]
    seam=statistics(first)
    # Verify the exact (ordinary Parseval) Haar accounting from 02 September.
    h_n=2**18
    h_l=((codes[:h_n]>>1)&1).astype(float)
    h_r=(codes[:h_n]&1).astype(float)
    twin_count=float(h_l@h_r)
    bed=float(h_l.sum()*h_r.sum()/h_n)
    detail_products=[]
    while len(h_l)>1:
        dl=(h_l[::2]-h_l[1::2])/np.sqrt(2)
        dr=(h_r[::2]-h_r[1::2])/np.sqrt(2)
        detail_products.append(float(dl@dr))
        h_l=(h_l[::2]+h_l[1::2])/np.sqrt(2)
        h_r=(h_r[::2]+h_r[1::2])/np.sqrt(2)
    haar={'N':h_n,'twin_count':twin_count,'coarse_bed':bed,
          'signed_detail_sum':float(sum(detail_products)),
          'roundtrip_error':float(bed+sum(detail_products)-twin_count),
          'detail_products_fine_to_coarse':detail_products,
          'meaning':'An orthonormal identity valid for arbitrary real sequences; not evidence of a prime-specific gate.'}
    wheel=[]
    for cutoff in (5,7,13,31):
        kk=k[:1_000_000];l=6*kk-1;r=6*kk+1
        a=np.ones(len(kk),bool);b=a.copy()
        for p in np.flatnonzero(primes[:cutoff+1]):
            if p<5:continue
            a&=(l%p!=0)|(l==p);b&=(r%p!=0)|(r==p)
        wheel.append({'prime_cutoff':cutoff,**statistics(2*a.astype(np.int8)+b.astype(np.int8))})

    # Explicitly a NEW protocol, historical model/split/threshold unrecovered.
    # Nonoverlapping512 cells. A threshold fixed from the firsthalf only.
    n=len(first)//512
    arr=first[:n*512].reshape(n,512)
    window=[]
    for target,count_array in [('activity',(arr>0).sum(1)),('twins',(arr==3).sum(1))]:
        m=n//2;threshold=float(np.median(count_array[:m]))
        y=(count_array[1:]>threshold).astype(int)
        prev=count_array[:-1].astype(float)
        time_score=-np.arange(n-1,dtype=float)
        for label,mask in [('all_pairs_descriptive',np.ones(n-1,bool)),
                           ('chronological_heldout_second_half',np.arange(1,n)>=m)]:
            yy=y[mask]
            window.append({'target':target,'evaluation':label,'window_size':512,
              'threshold_train_median_count':threshold,'n':len(yy),
              'positive_fraction':float(yy.mean()),
              'trend_only_auc':float(roc_auc_score(yy,time_score[mask])),
              'previous_count_auc':float(roc_auc_score(yy,prev[mask]))})

    out={'date':'2026-11-15','historical_scripts_reproduced':False,
      'protocol':'Reconstruction of visible 16 March algorithm, independent seed0..19 composition-preserving shuffle controls; July10 window metrics NOT matched.',
      'source_conversations':{'six_layer_rule_seq':10092,'six_layer_result_seq':10093,
                              'million_counts_seam_window_seq':14052},
      'k_max':3000000,'true_orient':actual,'true_twin_only':actual_twin,
      'shuffle_controls_aggregate':aggregate,'shuffle_controls':controls,
      'independent_row_null_theory':theoretical,
      'million_seam_reconstruction':seam,'simple_wheel_sequence_controls':wheel,
      'haar_identity_reconstruction':haar,
      'new_window_protocol_baselines':window,'elapsed_seconds':time.perf_counter()-start}
    (HERE/'dna_sequence_results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='shuffle_controls'},indent=2,ensure_ascii=False))


if __name__=='__main__':main()
