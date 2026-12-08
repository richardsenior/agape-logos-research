from __future__ import annotations
import hashlib,json,unittest
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]


def load(name): return json.loads((ROOT/name).read_text(encoding='utf-8'))
def sha(path):
    h=hashlib.sha256();
    with path.open('rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

class TestMRKv04(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=load('config/frozen_protocol.json'); cls.seal=load('config/protocol_seal.json')
        cls.dev=load('results/development_discovery.json'); cls.summary=load('results/sealed_test_summary.json')
        cls.metrics=pd.read_csv(ROOT/'results/sealed_test_metrics.csv')
        cls.comp=pd.read_csv(ROOT/'results/sealed_test_comparisons.csv')
    def test_protocol_hash(self):
        canonical=json.dumps(self.cfg,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(canonical).hexdigest(),self.seal['protocol_sha256'])
    def test_source_hashes(self):
        self.assertEqual(sha(ROOT/'data/raw/SilverboxFiles.zip'),self.cfg['official_sources']['silverbox']['expected_sha256'])
        self.assertEqual(sha(ROOT/'data/raw/CascadedTanksFiles.zip'),self.cfg['official_sources']['cascaded_tanks']['expected_sha256'])
    def test_official_splits(self):
        m=load('manifests/official_split_manifest.json')
        self.assertEqual(m['silverbox']['train_val_samples'],65062)
        self.assertEqual(m['silverbox']['test_multisine_samples'],21688)
        self.assertEqual(m['cascaded_tanks']['train_val_samples'],1024)
        self.assertEqual(m['cascaded_tanks']['test_samples'],1024)
        self.assertEqual(m['silverbox']['state_initialization'],50)
    def test_no_test_selection_flag(self):
        self.assertFalse(self.dev['official_test_used_for_selection'])
        self.assertTrue(self.summary['gates']['official_test_not_used_for_selection'])
    def test_selected_chains(self):
        self.assertEqual(self.summary['selected_chains']['silverbox'],['PORT','REFINE','EXTEND'])
        self.assertEqual(self.summary['selected_chains']['cascaded_tanks'],['PORT','BRANCH','REFINE'])
        self.assertEqual(self.summary['selected_chains']['bouc_wen_control'],['PORT','CYCLE','EXTEND'])
    def test_partial_verdict_and_negative_gate_preserved(self):
        self.assertEqual(self.summary['verdict'],'PARTIAL_PASS_MECHANISM_TRANSFER_WITH_EXTERNAL_LIMITATIONS')
        self.assertTrue(self.summary['gates']['silverbox_external_gain_all_reported_splits'])
        self.assertFalse(self.summary['gates']['cascaded_tanks_external_branch_gain'])
        self.assertTrue(self.summary['gates']['bouc_wen_external_cycle_gain'])
    def test_causal_tail_and_stability(self):
        self.assertTrue(np.all(self.metrics.causal_tail_invariance_max_abs.to_numpy()==0))
        finals=self.metrics[self.metrics.model=='mrk_final']
        self.assertTrue(np.all(finals.clip_rate.to_numpy()<=0.001))
    def test_key_metrics(self):
        q=self.metrics.set_index(['dataset','split','model'])
        self.assertAlmostEqual(q.loc[('silverbox','silverbox_test_multisine','mrk_final'),'rmse_reported'],0.3790555047395343,places=12)
        self.assertAlmostEqual(q.loc[('cascaded_tanks','cascaded_tanks_test','mrk_final'),'rmse_native'],0.7588481150541381,places=12)
        self.assertAlmostEqual(q.loc[('bouc_wen_control','independent_seed_test','mrk_final'),'nrmse'],0.298814,places=5)
    def test_prediction_file_hashes(self):
        for name,expected in self.summary['prediction_hashes'].items():
            self.assertEqual(sha(ROOT/'results'/'predictions'/name),expected)
    def test_posthoc_is_separate(self):
        p=load('results/posthoc/posthoc_summary.json')
        self.assertEqual(p['status'],'POSTHOC_EXPLORATORY_DOES_NOT_CHANGE_SEALED_VERDICT')
        self.assertEqual(load('results/sealed_test_summary.json')['verdict'],self.summary['verdict'])
    def test_v03_dependency_rerun(self):
        self.assertEqual((ROOT/'logs/v03_dependency_recompute.exitcode').read_text().strip(),'0')
        text=(ROOT/'logs/v03_dependency_recompute.log').read_text(errors='replace')
        self.assertIn('"passed": 22',text)
        self.assertIn('"total": 22',text)

if __name__=='__main__': unittest.main()
