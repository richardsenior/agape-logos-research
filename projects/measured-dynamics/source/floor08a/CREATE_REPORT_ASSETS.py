from __future__ import annotations
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parent; FIG=ROOT/'results'/'figures'; FIG.mkdir(parents=True,exist_ok=True)
raw=json.loads((ROOT/'results'/'raw_discovery.json').read_text())
diag=json.loads((ROOT/'results'/'raw_holdout_diagnostics.json').read_text())
ctl=json.loads((ROOT/'results'/'control_summary.json').read_text())

# 1. Development first-axis gains.
depths=np.arange(1,4); width=.34
s=[100*raw['silverbox']['stages'][i]['axis_certificates'][0]['median_gain'] for i in range(3)]
t=[100*raw['cascaded_tanks']['stages'][i]['axis_certificates'][0]['median_gain'] for i in range(3)]
fig,ax=plt.subplots(figsize=(9,5))
ax.bar(depths-width/2,s,width,label='Silverbox')
ax.bar(depths+width/2,t,width,label='Cascaded Tanks')
ax.axhline(2.5,linestyle='--',label='próg narodzin 2,5%')
ax.axhline(0,linewidth=.8)
ax.set_xticks(depths); ax.set_xlabel('Głębokość relacyjnego liftu'); ax.set_ylabel('Mediana zysku między środowiskami [%]')
ax.set_title('MRK v0.8A — surowe kandydackie osie'); ax.legend(); fig.tight_layout(); fig.savefig(FIG/'01_raw_development_gains.png',dpi=180); plt.close(fig)

# 2. Canonical versus topology-destroyed holdout gains.
rows=diag['holdout_depth_diagnostics']; can=[100*r['floor_gain'] for r in rows]; top=[100*r['topology_gain'] for r in rows]
labels=[f"{'SB' if r['system']=='SILVERBOX' else 'CT'}-d{r['depth']}-{r['dataset'][:4]}" for r in rows]
fig,ax=plt.subplots(figsize=(8,6))
ax.scatter(top,can,s=38)
lo=min(min(top),min(can))-1; hi=max(max(top),max(can))+1
ax.plot([lo,hi],[lo,hi],linestyle='--',label='brak przewagi topologicznej')
for x,y,l in zip(top,can,labels): ax.annotate(l,(x,y),fontsize=7,xytext=(3,3),textcoords='offset points')
ax.set_xlabel('Zysk topology-destroyed [%]'); ax.set_ylabel('Zysk właściwego liftu [%]')
ax.set_title('Diagnostyka holdoutu odrzuconych kandydatów'); ax.legend(); fig.tight_layout(); fig.savefig(FIG/'02_holdout_topology_specificity.png',dpi=180); plt.close(fig)

# 3. Measured-carrier controls.
names=['rank 1\nwykryta','rank 2\nwykryte','null\nfałszywe']
vals=[len(ctl['positive_rank1']['selected_ranks']) and ctl['positive_rank1']['selected_ranks'][0],len(ctl['positive_rank2']['selected_ranks']) and ctl['positive_rank2']['selected_ranks'][0],len(ctl['null']['selected_ranks'])]
fig,ax=plt.subplots(figsize=(7,5)); ax.bar(names,vals)
ax.set_ylabel('Liczba skrystalizowanych osi'); ax.set_ylim(0,2.4)
ax.set_title('Czułość i swoistość na zmierzonym nośniku')
for i,v in enumerate(vals): ax.text(i,v+.05,str(v),ha='center')
fig.tight_layout(); fig.savefig(FIG/'03_measured_carrier_controls.png',dpi=180); plt.close(fig)

# 4. Cascaded Tanks long free-run.
d=np.load(ROOT/'results'/'tanks_depth2_free_run.npz'); truth=d['truth']; base=d['base_prediction']; full=d['full_prediction']
a=12;b=min(len(truth)-12,700)
fig,ax=plt.subplots(figsize=(11,5))
ax.plot(np.arange(a,b),truth[a:b],label='pomiar',linewidth=1.2)
ax.plot(np.arange(a,b),base[a:b],label='baza',linewidth=1.0)
ax.plot(np.arange(a,b),full[a:b],label='odrzucony depth-2',linewidth=1.0)
ax.set_xlabel('Próbka'); ax.set_ylabel('Wyjście znormalizowane')
ax.set_title('Cascaded Tanks — ciągły free-run bez resetu'); ax.legend(); fig.tight_layout(); fig.savefig(FIG/'04_tanks_depth2_free_run.png',dpi=180); plt.close(fig)

# 5. Holdout witnesses for positive controls.
p1=100*ctl['positive_rank1']['holdout']['axis_witnesses'][0]['marginal_gain']
p2=[100*w['marginal_gain'] for w in ctl['positive_rank2']['holdout']['axis_witnesses']]
fig,ax=plt.subplots(figsize=(7,5)); labels=['rank1-oś1','rank2-oś1','rank2-oś2']; vv=[p1,*p2]
ax.bar(labels,vv); ax.axhline(2.5,linestyle='--',label='minimum 2,5%')
ax.set_ylabel('Leave-one-axis-out witness [%]'); ax.set_title('Indywidualna konieczność osi na holdoucie'); ax.legend()
fig.tight_layout(); fig.savefig(FIG/'05_positive_axis_witnesses.png',dpi=180); plt.close(fig)
print('created 5 figures')
