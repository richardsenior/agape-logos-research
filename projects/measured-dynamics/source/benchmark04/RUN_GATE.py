from __future__ import annotations
import csv,hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent

def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def sha(p):
 h=hashlib.sha256()
 with (ROOT/p).open('rb') as f:
  for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
 return h.hexdigest()

def add(rows,gate,category,passed,evidence,required=True):
 rows.append({'gate':gate,'category':category,'passed':bool(passed),'status':'PASS' if passed else 'FAIL','required_for_full_pass':bool(required),'evidence':str(evidence)})

def main():
 cfg=load('config/frozen_protocol.json'); seal=load('config/protocol_seal.json'); summary=load('results/sealed_test_summary.json'); dev=load('results/development_discovery.json')
 metrics=pd.read_csv(ROOT/'results/sealed_test_metrics.csv'); comp=pd.read_csv(ROOT/'results/sealed_test_comparisons.csv'); cand=pd.read_csv(ROOT/'results/development_candidate_table.csv'); boot=pd.read_csv(ROOT/'results/posthoc/paired_block_bootstrap.csv')
 rows=[]
 canonical=json.dumps(cfg,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
 add(rows,'protocol_hash','integrity',hashlib.sha256(canonical).hexdigest()==seal['protocol_sha256'],seal['protocol_sha256'])
 add(rows,'silverbox_source_hash','integrity',sha('data/raw/SilverboxFiles.zip')==cfg['official_sources']['silverbox']['expected_sha256'],sha('data/raw/SilverboxFiles.zip'))
 add(rows,'tanks_source_hash','integrity',sha('data/raw/CascadedTanksFiles.zip')==cfg['official_sources']['cascaded_tanks']['expected_sha256'],sha('data/raw/CascadedTanksFiles.zip'))
 splits=load('manifests/official_split_manifest.json')
 split_ok=(splits['silverbox']['train_val_samples']==65062 and splits['silverbox']['test_multisine_samples']==21688 and splits['cascaded_tanks']['train_val_samples']==1024 and splits['cascaded_tanks']['test_samples']==1024)
 add(rows,'official_split_reproduction','integrity',split_ok,json.dumps(splits,separators=(',',':')))
 add(rows,'development_test_isolation_flag','integrity',not dev['official_test_used_for_selection'],dev['official_test_used_for_selection'])
 add(rows,'causal_tail_invariance','integrity',bool((metrics.causal_tail_invariance_max_abs==0).all()),metrics.causal_tail_invariance_max_abs.max())
 add(rows,'final_numerical_stability','integrity',bool((metrics.loc[metrics.model=='mrk_final','clip_rate']<=0.001).all()),metrics.loc[metrics.model=='mrk_final','clip_rate'].max())
 det=load('results/determinism_certificate.json')
 add(rows,'deterministic_prediction_and_refit','reproducibility',det['status']=='PASS',det['status'])
 add(rows,'v03_dependency_recompute','reproducibility',(ROOT/'logs/v03_dependency_recompute.exitcode').read_text().strip()=='0','exit 0; 22/22 in log')

 # Compile + unit tests.
 pyfiles=[str(p) for p in ROOT.glob('*.py')]+[str(p) for p in (ROOT/'src').glob('*.py')]+[str(p) for p in (ROOT/'tests').glob('*.py')]
 cp=subprocess.run([sys.executable,'-m','py_compile',*pyfiles],capture_output=True,text=True)
 add(rows,'python_compilation','reproducibility',cp.returncode==0,cp.stderr[-500:] or 'all modules compiled')
 ut=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
 (ROOT/'logs'/'unit_tests.log').write_text(ut.stdout+'\n'+ut.stderr,encoding='utf-8')
 add(rows,'unit_tests','reproducibility',ut.returncode==0,'11 tests; see logs/unit_tests.log')

 chains=summary['selected_chains']
 add(rows,'silverbox_chain_pretest','development',chains['silverbox']==['PORT','REFINE','EXTEND'],chains['silverbox'])
 add(rows,'tanks_chain_pretest','development',chains['cascaded_tanks']==['PORT','BRANCH','REFINE'],chains['cascaded_tanks'])
 add(rows,'bouc_wen_chain_pretest','development',chains['bouc_wen_control']==['PORT','CYCLE','EXTEND'],chains['bouc_wen_control'])
 # H4: each selected specialized operation beat its matched control when accepted.
 checks=[]
 for dataset,op in [('silverbox','REFINE'),('cascaded_tanks','BRANCH'),('bouc_wen_control','CYCLE')]:
  q=cand[(cand.dataset==dataset)&(cand.operation==op)&(cand.passes==True)]
  checks.append((not q.empty) and bool((q.control_gain>=0.05).any()) and bool((q.control_win_rate>=2/3).any()))
 add(rows,'matched_control_requirement_on_development','development',all(checks),checks)

 # External gates.
 for split in ['silverbox_test_multisine','silverbox_test_arrow_full','silverbox_test_arrow_no_extrapolation']:
  r=comp[(comp.dataset=='silverbox')&(comp.split==split)].iloc[0]
  add(rows,f'external_gain_{split}','external_measured',r.relative_gain_vs_port>=0.05,f'{100*r.relative_gain_vs_port:.4f}%')
 tr=comp[comp.dataset=='cascaded_tanks'].iloc[0]
 add(rows,'external_gain_cascaded_tanks_BRANCH','external_measured',tr.relative_gain_vs_mechanism_ablation>=0.05,f'{100*tr.relative_gain_vs_mechanism_ablation:.4f}%')
 br=comp[comp.dataset=='bouc_wen_control'].iloc[0]
 add(rows,'external_gain_bouc_wen_CYCLE','positive_control',br.relative_gain_vs_mechanism_ablation>=0.10,f'{100*br.relative_gain_vs_mechanism_ablation:.4f}%')

 # Posthoc sign/stability diagnostics (not full-pass prerequisites).
 for dataset,expected_sign in [('silverbox',1),('cascaded_tanks',-1),('bouc_wen_control',1)]:
  q=boot[(boot.dataset==dataset)&(boot.comparator=='mechanism_ablation')]
  if dataset=='silverbox': passed=bool((q.gain_ci_2_5>0).all())
  elif dataset=='cascaded_tanks': passed=bool((q.gain_ci_97_5<0).all())
  else: passed=bool((q.gain_ci_2_5>0).all())
  add(rows,f'bootstrap_sign_{dataset}','posthoc_diagnostic',passed,f'CI rows={len(q)}',required=False)
 add(rows,'posthoc_separation','integrity',load('results/posthoc/posthoc_summary.json')['status']=='POSTHOC_EXPLORATORY_DOES_NOT_CHANGE_SEALED_VERDICT','explicit status flag')

 docs=['README.md','FOUNDATIONS_EXTENSION_MRK_v0_4.md','THEOREM_MAP_PL.md','docs/01_PROTOCOL_POMIAROWY_PL.md','docs/02_FORMALIZACJA_LANCUCHA_RESIDUALU_PL.md','docs/03_RAPORT_WYNIKOW_PL.md','docs/04_ANALIZA_NEGATYWNEJ_BRAMY_CASCADED_TANKS_PL.md','docs/05_GRANICE_ROSZCZEN_PL.md','docs/06_NASTEPNY_MODUL_PL.md']
 add(rows,'documentation_complete','reproducibility',all((ROOT/p).exists() for p in docs),f'{len(docs)} documents')
 add(rows,'figures_complete','reproducibility',len(list((ROOT/'results/figures').glob('*.png')))>=8,f"{len(list((ROOT/'results/figures').glob('*.png')))} figures")

 df=pd.DataFrame(rows)
 df.to_csv(ROOT/'results/gate_matrix.csv',index=False)
 required=df[df.required_for_full_pass]
 integrity_ok=bool(df[(df.category.isin(['integrity','reproducibility'])) & df.required_for_full_pass].passed.all())
 measured=df[df.category=='external_measured']
 full=bool(required.passed.all())
 partial=integrity_ok and bool(measured.passed.any()) and bool(df[df.gate=='external_gain_bouc_wen_CYCLE'].iloc[0].passed)
 verdict='PASS_MEASURED_EXTERNAL_RESIDUAL_CHAIN_TRANSFER' if full else ('PARTIAL_PASS_MECHANISM_TRANSFER_WITH_EXTERNAL_LIMITATIONS' if partial else 'FAIL_EXTERNAL_TRANSFER_GATE')
 out={
  'verdict':verdict,
  'matches_sealed_verdict':verdict==summary['verdict'],
  'passed_total':int(df.passed.sum()),'total':int(len(df)),
  'passed_required_for_full':int(required.passed.sum()),'required_for_full_total':int(len(required)),
  'failed_required_gates':df[(df.required_for_full_pass)&(~df.passed)].gate.tolist(),
  'integrity_ok':integrity_ok,
 }
 (ROOT/'results/validation_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
 print(json.dumps(out,indent=2))
 return 0 if out['matches_sealed_verdict'] and integrity_ok else 1
if __name__=='__main__': raise SystemExit(main())
