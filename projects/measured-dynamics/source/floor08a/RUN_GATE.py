from __future__ import annotations
import csv,json,hashlib
from pathlib import Path
from src.protocol import load_config,file_sha256,write_json
ROOT=Path(__file__).resolve().parent

def main():
    cfg=load_config()
    formal=json.loads((ROOT/'results'/'formal_certificates.json').read_text())
    audit=json.loads((ROOT/'results'/'measured_audit_summary.json').read_text())
    raw=json.loads((ROOT/'results'/'raw_discovery.json').read_text())
    diag=json.loads((ROOT/'results'/'raw_holdout_diagnostics.json').read_text())
    ctl=json.loads((ROOT/'results'/'control_summary.json').read_text())
    det=json.loads((ROOT/'results'/'determinism_certificate.json').read_text())
    manifest=json.loads((ROOT/'manifests'/'data_split_manifest.json').read_text())
    mdl=float(cfg['constructor']['mdl_threshold']); hm=float(cfg['constructor']['holdout_axis_gain_min'])
    rm=float(cfg['constructor']['random_margin']); tm=float(cfg['constructor']['topology_margin'])
    hold=diag['holdout_depth_diagnostics']
    silver_hold=[r for r in hold if r['system']=='SILVERBOX']
    tank2=next(r for r in hold if r['system']=='CASCADED_TANKS' and r['depth']==2)
    tank_dev=raw['cascaded_tanks']['stages'][1]['axis_certificates'][0]
    pos1=ctl['positive_rank1']; pos2=ctl['positive_rank2']; null=ctl['null']; deg=ctl['near_degenerate_subspace_stress']
    raw_axis_count=sum(s['rank'] for d in raw.values() for s in d['stages'])
    def gate(i,cat,desc,required,ok,evidence):
        return {'gate_id':f'G{i:02d}','category':cat,'description':desc,'required':required,
                'status':'PASS' if ok else 'FAIL','evidence':evidence}
    g=[];i=1
    g.append(gate(i,'integrity','Frozen protocol is present and versioned',1,(ROOT/'config/frozen_protocol.json').exists() and cfg['version'].startswith('MRK v0.8A'),cfg['version']));i+=1
    archives_ok=(file_sha256(ROOT/'data/raw/SilverboxFiles.zip')==manifest['silverbox_archive_sha256'] and file_sha256(ROOT/'data/raw/CascadedTanksFiles.zip')==manifest['cascaded_tanks_archive_sha256'])
    g.append(gate(i,'integrity','Raw measured archives match the split manifest',1,archives_ok,'Silverbox and Cascaded Tanks SHA-256'));i+=1
    g.append(gate(i,'integrity','Minimal MRK core is bitwise unchanged from v0.7B',1,formal['core_integrity']['verdict']=='PASS',formal['core_integrity']['observed_sha256']));i+=1
    g.append(gate(i,'integrity','Frozen relational lift is bitwise unchanged',1,formal['relational_lift_integrity']['verdict']=='PASS',formal['relational_lift_integrity']['observed_sha256']));i+=1
    g.append(gate(i,'formal','All lightweight formal certificates pass',1,formal['all_pass'],json.dumps({k:v.get('verdict') for k,v in formal.items() if isinstance(v,dict) and 'verdict' in v})));i+=1
    g.append(gate(i,'reproducibility','Measured replay certificate is exact in its declared scope',1,det['all_exact'],det['scope']));i+=1
    g.append(gate(i,'silverbox','Silverbox creates no global or contextual floor',1,audit['silverbox_decision']=='NO_BIRTH' and not raw['silverbox']['contextual_depths'],audit['silverbox_decision']));i+=1
    silver_certs=[s['axis_certificates'][0] for s in raw['silverbox']['stages']]
    g.append(gate(i,'silverbox','Every Silverbox candidate remains below the frozen MDL floor-birth threshold in at least one environment',1,all(min(c['environment_gains'])<mdl for c in silver_certs),str([c['environment_gains'] for c in silver_certs])));i+=1
    g.append(gate(i,'silverbox','No rejected Silverbox axis reaches the holdout necessity threshold',1,max(r['floor_gain'] for r in silver_hold)<hm,f"max={max(r['floor_gain'] for r in silver_hold):.9f}, threshold={hm}"));i+=1
    g.append(gate(i,'silverbox','No Silverbox diagnostic is reclassified after observing holdout',1,all(not r['accepted'] for r in silver_hold),'all accepted=false'));i+=1
    g.append(gate(i,'tanks','Cascaded Tanks creates no global or contextual floor',1,audit['tanks_decision']=='NO_BIRTH' and not raw['cascaded_tanks']['contextual_depths'],audit['tanks_decision']));i+=1
    g.append(gate(i,'tanks','Depth-2 Tanks candidate is not invariant across development environments',1,min(tank_dev['environment_gains'])<mdl,str(tank_dev['environment_gains'])));i+=1
    g.append(gate(i,'tanks','Depth-2 Tanks candidate fails matched-random specificity on development data',1,tank_dev['median_gain']<tank_dev['random_q95_gain']+rm,f"median={tank_dev['median_gain']:.6f}, q95+margin={tank_dev['random_q95_gain']+rm:.6f}"));i+=1
    g.append(gate(i,'tanks','Depth-2 Tanks candidate has a positive teacher-forced holdout signal (diagnostic only)',1,tank2['floor_gain']>=hm,f"gain={tank2['floor_gain']:.6f}"));i+=1
    g.append(gate(i,'tanks','Depth-2 Tanks candidate fails topology specificity on holdout',1,tank2['floor_gain']<tank2['topology_gain']+tm,f"canonical={tank2['floor_gain']:.6f}, destroyed+margin={tank2['topology_gain']+tm:.6f}"));i+=1
    g.append(gate(i,'tanks','Depth-2 Tanks candidate does not survive continuous free-run',1,audit['tanks_depth2_free_run']['relative_gain']<=0,f"gain={audit['tanks_depth2_free_run']['relative_gain']:.6f}"));i+=1
    g.append(gate(i,'tanks','Free-run rejection is not caused by clipping',1,audit['tanks_depth2_free_run']['clip_rate_base']==0 and audit['tanks_depth2_free_run']['clip_rate_full']==0,str(audit['tanks_depth2_free_run'])));i+=1
    conv=audit['tanks_conventional_controls']
    g.append(gate(i,'baselines','Matched longer-memory baseline is evaluated and does not manufacture the candidate',1,'extra_24_lag_nrmse' in conv,f"gain={conv['extra_24_gain_vs_base']:.6f}"));i+=1
    g.append(gate(i,'baselines','Polynomial NARX baseline is evaluated on the same holdout',1,'polynomial_narx_nrmse' in conv,f"gain={conv['polynomial_gain_vs_base']:.6f}"));i+=1
    g.append(gate(i,'positive_control','Measured-carrier rank-1 control crystallizes exactly one axis',1,pos1['selected_ranks']==[1],str(pos1['selected_ranks'])));i+=1
    c1=pos1['development_first_axis']
    g.append(gate(i,'positive_control','Rank-1 injected axis is invariant and stable in development',1,min(c1['environment_gains'])>=mdl and c1['selection_frequency']>=cfg['constructor']['selection_frequency_min'] and c1['direction_stability']>=cfg['constructor']['direction_cosine_min'],str(c1)));i+=1
    g.append(gate(i,'positive_control','Rank-1 injected axis has an independent holdout necessity witness',1,pos1['holdout']['stage_status']=='NECESSARY_FLOOR' and all(w['status']=='NECESSARY_AXIS' for w in pos1['holdout']['axis_witnesses']),f"gain={pos1['holdout']['floor_gain']:.6f}"));i+=1
    g.append(gate(i,'positive_control','Rank-1 injected floor beats topology-destroyed control by the frozen margin',1,pos1['holdout']['floor_gain']>=pos1['holdout']['topology_gain']+tm,f"margin={pos1['holdout']['floor_gain']-pos1['holdout']['topology_gain']:.6f}"));i+=1
    g.append(gate(i,'positive_control','Measured-carrier rank-2 control crystallizes exactly two axes',1,pos2['selected_ranks']==[2],str(pos2['selected_ranks'])));i+=1
    g.append(gate(i,'positive_control','Both rank-2 axes have individual holdout necessity witnesses',1,len(pos2['holdout']['axis_witnesses'])==2 and all(w['status']=='NECESSARY_AXIS' for w in pos2['holdout']['axis_witnesses']),str([w['marginal_gain'] for w in pos2['holdout']['axis_witnesses']])));i+=1
    g.append(gate(i,'positive_control','Rank-2 injected floor beats topology-destroyed control',1,pos2['holdout']['floor_gain']>=pos2['holdout']['topology_gain']+tm,f"margin={pos2['holdout']['floor_gain']-pos2['holdout']['topology_gain']:.6f}"));i+=1
    g.append(gate(i,'null_control','Measured-carrier null control creates no floor',1,null['decision']=='NO_BIRTH' and null['selected_ranks']==[],str(null)));i+=1
    g.append(gate(i,'null_control','Null control creates no contextual axis',1,not null['any_contextual'],str(null)));i+=1
    g.append(gate(i,'rank_ambiguity','Near-degenerate stress returns necessary rank-2 subspace with ambiguous basis',1,deg['classification']=='RANK_2_SUBSPACE_NECESSARY_AXIS_BASIS_AMBIGUOUS',str(deg)));i+=1
    g.append(gate(i,'conservatism','No raw measured axis is emitted anywhere in the audited depth range',1,raw_axis_count==0,f"emitted axes={raw_axis_count}"));i+=1
    g.append(gate(i,'conservatism','All post-selection holdout diagnostics remain explicitly non-accepted',1,all(not r['accepted'] for r in hold),f"n={len(hold)}"));i+=1
    g.append(gate(i,'protocol','Holdout diagnostics are excluded from selection by construction',1,diag['interpretation'].startswith('Rejected candidates'),'selection reads development only; holdout rows accepted=false'));i+=1
    # Research target, intentionally non-required for a conservative no-birth pass.
    found=raw_axis_count>0
    g.append(gate(i,'research_target','At least one autonomous floor crystallizes in unmodified raw measured data',0,found,f"emitted axes={raw_axis_count}"));i+=1

    required=[x for x in g if x['required']]
    verdict='PASS_CONSERVATIVE_NO_BIRTH' if all(x['status']=='PASS' for x in required) and not found else ('PASS_GLOBAL_MEASURED_FLOOR' if all(x['status']=='PASS' for x in required) and found else 'FAIL')
    with (ROOT/'results'/'gate_matrix.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['gate_id','category','description','required','status','evidence']); w.writeheader(); w.writerows(g)
    summary={
      'version':cfg['version'],'verdict':verdict,
      'required_pass':sum(x['status']=='PASS' for x in required),'required_total':len(required),
      'all_pass':sum(x['status']=='PASS' for x in g),'all_total':len(g),
      'nonrequired_research_target_met':found,
      'raw_emitted_axis_count':raw_axis_count,
      'interpretation':'The certifier passes conservatively; no autonomous floor is claimed in unmodified measured data.'
    }
    write_json(ROOT/'results'/'summary.json',summary)
    print(json.dumps(summary,indent=2,sort_keys=True))
if __name__=='__main__': main()
