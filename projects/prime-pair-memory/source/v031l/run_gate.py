#!/usr/bin/env python3
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent

def pospart(A):
    e,V=np.linalg.eigh((A+A.T)/2)
    return (V*np.clip(e,0,None))@V.T

def sqrt_psd(A):
    e,V=np.linalg.eigh((A+A.T)/2)
    return (V*np.sqrt(np.clip(e,0,None)))@V.T

def main():
    d=np.load(ROOT/'data'/'SCREW_BOUNDARY_FILLING_DATA.npz')
    G=d['gram']; L=np.linalg.cholesky(G)
    nested=pd.read_csv(ROOT/'results'/'NESTED_FILLING_SWEEP.csv')
    pair=pd.read_csv(ROOT/'results'/'TWIN_ANNULUS_SCHUR_SHELLS.csv')
    C1=np.array([[0.5]])
    C2=np.array([[0.5,0.4],[0.0,0.3]])
    D1=sqrt_psd(np.eye(1)-C1.T@C1)
    D2=sqrt_psd(np.eye(2)-C2.T@C2)
    out={
      'gram_reconstruction_error':float(np.max(np.abs(L@L.T-G))),
      'min_eigenvalue':float(np.linalg.eigvalsh(G)[0]),
      'min_schur_residual':float(nested.schur_residual.min()),
      'max_cholesky_compatibility_error':float(nested.cholesky_compatibility_error.max()),
      'min_pair_common':float(pair.common_residual.min()),
      'min_pair_difference':float(pair.difference_residual.min()),
      'max_pair_hadamard_offdiag':float(pair.hadamard_offdiag_abs.max()),
      'positive_part_exact_defect':float(pospart(np.array([[0.,1.],[1.,0.]]))[0,0]-pospart(np.array([[0.]]))[0,0]),
      'julia_defect_mismatch':float(np.linalg.norm(D2@np.array([1.,0.])-np.array([D1[0,0],0.]))),
      'hyperbolic_a':float(math.acosh(1.05)),
      'RH_PROVED':False
    }
    (ROOT/'results'/'REPRODUCED_METRICS.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps(out,indent=2))

if __name__=='__main__': main()
