# SPDX-FileCopyrightText: 2026 Agape Logos <https://www.agapelogos.pl>
# SPDX-License-Identifier: AGPL-3.0-or-later
from _verification import *

def check():
    import numpy as np
    pkg=ROOT/'source/benchmark04';sys.path.insert(0,str(pkg))
    from src.mrk_v04 import Model,simulate
    rows=[]
    for path in sorted((pkg/'results/predictions').glob('*.npz')):
        dataset,split,variant=path.stem.split('__')
        model=Model(**read(pkg/'models'/f'{dataset}_{variant}.json'))
        with np.load(path) as d:
            n=int(d['initialization'])
            prediction,clip=simulate(model,d['u'],d['y_true'][:n],n_init=n)
            changed=np.concatenate([d['y_true'][:n],np.full(len(prediction)-n,1e9)])
            alternative,_=simulate(model,d['u'],changed,n_init=n)
            row={'dataset':dataset,'split':split,'model':variant,'rmse_native':float(np.sqrt(np.mean((prediction[n:]-d['y_true'][n:])**2))),'max_abs_vs_archived_prediction':float(np.max(np.abs(prediction[n:]-d['y_pred'][n:]))),'max_abs_after_inaccessible_tail_change':float(np.max(np.abs(prediction-alternative))),'clip_rate':clip}
            assert row['max_abs_vs_archived_prediction']<1e-10 and row['max_abs_after_inaccessible_tail_change']==0
            rows.append(row)
    assert len(rows)==15
    save(OUT/'measured_frozen_replay.json',rows)
    floor=native('floor08a',['RUN_FORMAL_CERTIFICATES.py'],'floor_formal',['results/formal_certificates.json'])
    assert floor['outputs']['results/formal_certificates.json']['all_pass']
    return {'frozen_models':rows,'floor_formal':floor,'prediction_reference_scope':'Historical predictions strictly after initialization; Silverbox references are reattached, never recalculated by the importer.','scope':'15 symulacji z zamrożonych modeli oraz formalne kontrole 0.8A z pomiarami. Bez ponownego wyboru/fitu modeli 0.4 i bez pełnego discovery 0.8A.'}

def require_external_data():
    manifest=read(ROOT/'external_data/silverbox_manifest.json')
    missing=[row['path'] for row in manifest['required_local_files'] if not (ROOT/row['path']).is_file()]
    if not missing:
        return
    report={
        'date':datetime.now(timezone.utc).isoformat(),
        'status':'blocked_external_data',
        'scope':'No scientific replay was run. Missing external data is not a model failure or a passed check.',
        'message_pl':'Brak lokalnych danych Silverbox. Pobierz oryginalny ZIP z oficjalnej strony i uruchom importer. Nie wykonano oceny naukowej.',
        'message_en':'Local Silverbox data are missing. Obtain the original ZIP from the official page and run the importer. No scientific replay was performed.',
        'source':manifest['official_landing_page'],
        'command':'python prepare_external_data.py --silverbox-archive /path/to/SilverboxFiles.zip',
        'instructions':'external_data/README.md',
        'missing_files':missing,
    }
    save(OUT/'latest.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(2)

if __name__=='__main__':
    require_external_data()
    finish(check)

