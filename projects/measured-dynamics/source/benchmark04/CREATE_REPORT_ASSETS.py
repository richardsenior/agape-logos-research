from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
FIG=ROOT/'results'/'figures'; FIG.mkdir(parents=True,exist_ok=True)

# 1. External gains.
comp=pd.read_csv(ROOT/'results'/'sealed_test_comparisons.csv')
labels=[]; gains=[]
for _,r in comp.iterrows():
    split=r['split'].replace('silverbox_test_','SB: ').replace('cascaded_tanks_test','Tanks').replace('independent_seed_test','Bouc–Wen')
    labels.append(split)
    gains.append(100*r['relative_gain_vs_mechanism_ablation'])
plt.figure(figsize=(10,5.5))
plt.bar(np.arange(len(labels)),gains)
plt.axhline(0,linewidth=1)
plt.xticks(np.arange(len(labels)),labels,rotation=20,ha='right')
plt.ylabel('Zmiana RMSE względem ablacji [%]')
plt.title('Zapieczętowany transfer mechanizmu — wynik v0.4')
plt.tight_layout(); plt.savefig(FIG/'01_external_mechanism_gain.png',dpi=180); plt.close()

# 2. Development signatures.
dev=json.load(open(ROOT/'results'/'development_discovery.json'))['datasets']
labels=[]; final=[]; port=[]; abl=[]
for name in ['silverbox','cascaded_tanks','bouc_wen_control']:
    d=dev[name]
    labels.append({'silverbox':'Silverbox','cascaded_tanks':'Cascaded Tanks','bouc_wen_control':'Bouc–Wen'}[name])
    final.append(d['validation_median_nrmse'])
    port.append(d['port_only_baseline']['validation_median_nrmse'])
    abl.append(d['mechanism_ablation']['validation_median_nrmse'])
x=np.arange(3); w=.25
plt.figure(figsize=(9,5.5))
plt.bar(x-w,port,width=w,label='PORT only')
plt.bar(x,abl,width=w,label='ablacja mechanizmu')
plt.bar(x+w,final,width=w,label='łańcuch wybrany')
plt.xticks(x,labels); plt.ylabel('Mediana free-run NRMSE na walidacji')
plt.title('Podpisy rozwojowe wybrane przed testem')
plt.legend(); plt.tight_layout(); plt.savefig(FIG/'02_development_signatures.png',dpi=180); plt.close()

# Prediction helper.
def load_pred(name):
    z=np.load(ROOT/'results'/'predictions'/name)
    return z['y_true'],z['y_pred'],int(z['initialization'])

# 3 Silverbox crop.
y,pf,init=load_pred('silverbox__silverbox_test_multisine__mrk_final.npz')
_,pp,_=load_pred('silverbox__silverbox_test_multisine__port_only.npz')
a=init+2500; b=a+1000
plt.figure(figsize=(11,5.2))
plt.plot(np.arange(a,b),1000*y[a:b],label='pomiar')
plt.plot(np.arange(a,b),1000*pf[a:b],label='MRK final')
plt.plot(np.arange(a,b),1000*pp[a:b],label='PORT only',alpha=.75)
plt.xlabel('Próbka'); plt.ylabel('Wyjście [mV]')
plt.title('Silverbox — fragment oficjalnego testu multisine')
plt.legend(); plt.tight_layout(); plt.savefig(FIG/'03_silverbox_prediction_crop.png',dpi=180); plt.close()

# 4 Tanks full.
y,pf,init=load_pred('cascaded_tanks__test__mrk_final.npz')
_,pa,_=load_pred('cascaded_tanks__test__mechanism_ablation.npz')
plt.figure(figsize=(11,5.2))
plt.plot(np.arange(init,len(y)),y[init:],label='pomiar')
plt.plot(np.arange(init,len(y)),pf[init:],label='MRK: PORT+BRANCH+REFINE')
plt.plot(np.arange(init,len(y)),pa[init:],label='ablacja BRANCH: PORT+REFINE')
plt.xlabel('Próbka'); plt.ylabel('Poziom dolnego zbiornika [V]')
plt.title('Cascaded Tanks — negatywna brama transferu BRANCH')
plt.legend(); plt.tight_layout(); plt.savefig(FIG/'04_cascaded_tanks_prediction.png',dpi=180); plt.close()

# 5 Bouc-Wen crop.
y,pf,init=load_pred('bouc_wen_control__test__mrk_final.npz')
_,pa,_=load_pred('bouc_wen_control__test__mechanism_ablation.npz')
a=init+1000; b=a+1600
plt.figure(figsize=(11,5.2))
plt.plot(np.arange(a,b),y[a:b],label='symulowana prawda')
plt.plot(np.arange(a,b),pf[a:b],label='MRK z CYCLE')
plt.plot(np.arange(a,b),pa[a:b],label='ablacja CYCLE')
plt.xlabel('Próbka'); plt.ylabel('Przemieszczenie znormalizowane')
plt.title('Bouc–Wen — niezależne ziarno testowe')
plt.legend(); plt.tight_layout(); plt.savefig(FIG/'05_bouc_wen_prediction_crop.png',dpi=180); plt.close()

# 6 Tanks activation-rate shift.
act=pd.read_csv(ROOT/'results'/'posthoc'/'cascaded_tanks_branch_activation.csv')
cols=['y_high_rate','y_low_rate','u_high_rate','u_low_rate']
seg=['development_train','development_validation','official_test']
x=np.arange(len(cols)); w=.25
plt.figure(figsize=(10,5.5))
for i,s in enumerate(seg):
    r=act[act.segment==s].iloc[0]
    plt.bar(x+(i-1)*w,[100*r[c] for c in cols],width=w,label=s.replace('_',' '))
plt.xticks(x,['y high','y low','u high','u low'])
plt.ylabel('Aktywacja cechy [% próbek]')
plt.title('Cascaded Tanks — przesunięcie aktywacji BRANCH')
plt.legend(); plt.tight_layout(); plt.savefig(FIG/'06_tanks_branch_activation_shift.png',dpi=180); plt.close()

# 7 Exploratory references on tanks.
ref=pd.read_csv(ROOT/'results'/'posthoc'/'reference_and_ablation_metrics.csv')
q=ref[(ref.dataset=='cascaded_tanks') & (ref.audit_family=='conventional_reference')]
plt.figure(figsize=(8.5,5.2))
plt.bar(q.model,q.rmse)
plt.ylabel('Free-run RMSE [V]')
plt.title('Cascaded Tanks — eksploracyjne modele odniesienia')
plt.xticks(rotation=20,ha='right'); plt.tight_layout(); plt.savefig(FIG/'07_tanks_reference_models_posthoc.png',dpi=180); plt.close()

# 8 Bootstrap confidence intervals.
boot=pd.read_csv(ROOT/'results'/'posthoc'/'paired_block_bootstrap.csv')
boot=boot[boot.comparator=='mechanism_ablation'].copy()
labels=[]; points=[]; lo=[]; hi=[]
for _,r in boot.iterrows():
    labels.append(r['split'].replace('silverbox_test_','SB: ').replace('cascaded_tanks_test','Tanks').replace('independent_seed_test','Bouc–Wen'))
    points.append(100*r['gain_point_partitioned']); lo.append(100*r['gain_ci_2_5']); hi.append(100*r['gain_ci_97_5'])
points=np.array(points); lo=np.array(lo); hi=np.array(hi)
plt.figure(figsize=(10,5.5))
plt.errorbar(np.arange(len(labels)),points,yerr=np.vstack([points-lo,hi-points]),fmt='o',capsize=4)
plt.axhline(0,linewidth=1)
plt.xticks(np.arange(len(labels)),labels,rotation=20,ha='right')
plt.ylabel('Zmiana RMSE względem ablacji [%]')
plt.title('Eksploracyjny blokowy bootstrap sparowany (95% CI)')
plt.tight_layout(); plt.savefig(FIG/'08_bootstrap_gain_intervals.png',dpi=180); plt.close()

print('\n'.join(str(p.relative_to(ROOT)) for p in sorted(FIG.glob('*.png'))))
