from __future__ import annotations
import hashlib,json
from pathlib import Path
from src.protocol import load_config,write_json
from src.measured_data import load_tanks_development,load_silverbox_development,load_silverbox_holdouts
from src.measured_crystallizer import MeasuredCrystallizer,AxisCertificate
from RUN_MEASURED_AUDIT import stage_diagnostic
ROOT=Path(__file__).resolve().parent

def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def main():
    cfg=load_config(); raw=json.loads((ROOT/'results'/'raw_discovery.json').read_text())
    m=MeasuredCrystallizer(cfg)
    # Exact full replay on the small measured system.
    tanks=m.discover('CASCADED_TANKS',load_tanks_development()).to_jsonable()
    tanks_exact=canonical(tanks)==canonical(raw['cascaded_tanks'])
    # Exact reconstruction of one large-system frozen holdout diagnostic.
    silver_dev=load_silverbox_development(); hold=load_silverbox_holdouts()['SNLS_UNSEEN']
    cert=raw['silverbox']['stages'][0]['axis_certificates'][0]
    st=stage_diagnostic(m,silver_dev,1,cert)
    hr=m.evaluate_holdout(st,hold,'SNLS_UNSEEN')
    saved=json.loads((ROOT/'results'/'raw_holdout_diagnostics.json').read_text())
    ref=next(r for r in saved['holdout_depth_diagnostics'] if r['system']=='SILVERBOX' and r['depth']==1 and r['dataset']=='SNLS_UNSEEN')
    fields=['base_loss','full_loss','floor_gain','topology_loss','topology_gain']
    diffs={k:abs(float(getattr(hr,k))-float(ref[k])) for k in fields}
    out={
      'scope':'exact full replay for Cascaded Tanks plus exact frozen rank-1 holdout replay for Silverbox depth 1',
      'tanks_exact_json_match':tanks_exact,
      'tanks_original_sha256':hashlib.sha256(canonical(raw['cascaded_tanks'])).hexdigest(),
      'tanks_rerun_sha256':hashlib.sha256(canonical(tanks)).hexdigest(),
      'silverbox_holdout_max_abs_difference':max(diffs.values()),
      'silverbox_holdout_field_differences':diffs,
      'all_exact':bool(tanks_exact and max(diffs.values())==0.0),
    }
    write_json(ROOT/'results'/'determinism_certificate.json',out)
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__': main()
