from pathlib import Path
from src.formal_challenges import write_formal_challenges
from src.io_utils import read_json, sha256_file, stable_hash, write_json, write_text

ROOT = Path(__file__).resolve().parent
challenge = write_formal_challenges(ROOT, seed=2402)
upstream_root = ROOT.parent / "MRK_RELATIONAL_INTERMEDIATE_LANGUAGE_FREEZE_AND_CROSS_PILLAR_CONFORMANCE_v0_24A"
upstream_zip = ROOT.parent / "MRK_RELATIONAL_INTERMEDIATE_LANGUAGE_FREEZE_AND_CROSS_PILLAR_CONFORMANCE_v0_24A.zip"
upstream = {
    "version": "v0.24A",
    "package_sha256": sha256_file(upstream_zip),
    "mrk_ril_spec_sha256_upstream": sha256_file(upstream_root / "spec/MRK_RIL_1_0_SPEC_PL.md"),
    "mrk_ril_spec_sha256_local": sha256_file(ROOT / "spec/MRK_RIL_1_0_SPEC_PL.md"),
    "spec_unchanged": sha256_file(upstream_root / "spec/MRK_RIL_1_0_SPEC_PL.md") == sha256_file(ROOT / "spec/MRK_RIL_1_0_SPEC_PL.md"),
}
write_json(ROOT / "config/upstream_v0_24A.json", upstream)

protocol = {
    "version": "v0.24B",
    "title": "MRK Relational Pillar Adapter Compiler and Blind Bisimulation",
    "language": "MRK-RIL 1.0 unchanged from v0.24A",
    "primitive_operations": ["ROUTE", "WRITE", "RECHART"],
    "locked_meta_operation": "EXTEND",
    "compiler": {
        "source_schema": "spec/adapter_source.schema.json",
        "additional_properties": "forbidden",
        "expression_whitelist": ["column", "const", "add", "sub", "mul", "div", "neg", "abs", "log", "log1p", "sin", "cos", "wrap_pi"],
        "compile_phase": "calibration segment only",
        "forbidden_target_columns": "hard error",
        "determinism": "canonical JSON plus SHA-256 receipt",
    },
    "formal_blind_challenge": {
        **challenge,
        "evaluator_visibility": "opaque state/action labels and transition/output tables; hidden isomorphism withheld until unblind",
        "required_positive": "exact opaque target accepted",
        "required_negative": "single-edge near miss rejected",
    },
    "frozen_source_operator": {
        "adapter": "adapters/eeg_source.json",
        "state_space": ["Q00", "Q01", "Q10", "Q11"],
        "operator": "Dirichlet-0.5 smoothed 4x4 transition kernel learned on EEG calibration only",
        "development_use": "freeze mean-row-JSD tolerance as source development JSD plus 0.01",
        "holdout_use": "evaluation only; no refit",
    },
    "blind_targets": [
        "adapters/protein_target.json",
        "adapters/water_target.json",
        "EEG own chronological holdout replication"
    ],
    "operator_acceptance": {
        "all_required": True,
        "kernel_distance": "target holdout mean row Jensen-Shannon divergence <= EEG development divergence + 0.01",
        "specificity": "95% moving-block bootstrap lower confidence bound of gain over frozen EEG persistence-only null > 0",
        "near_oracle": "frozen EEG loss <= target-calibrated loss + 0.05 bits per transition",
        "smoothing": 0.5,
        "bootstrap_replicates": 2000,
        "block_length": 64,
        "seed": 2402
    },
    "claim_boundary": {
        "schema_bisimulation": "The quadrant XOR skeleton is compiler-induced and never counts as a physical mechanism.",
        "formal_positive": "Validates compiler/evaluator only.",
        "measured_transfer": "May certify a frozen operator only if all preregistered criteria pass without refit.",
        "water": "Project-derived output; cannot independently certify physics.",
    },
    "blind_status": {
        "formal": "COMPUTATIONALLY_BLIND_TO_HIDDEN_ISOMORPHISM_DURING_EVALUATION",
        "empirical": "POST_EXPLORATORY_PROTOCOL_SEALED_REPLAY_NOT_INVESTIGATOR_BLIND",
        "disclosure": "Dataset identities and some exploratory summaries were visible before the official replay. No independent investigator-blind claim is made."
    },
    "seed": 2402,
}
write_json(ROOT / "config/frozen_protocol.json", protocol)
sealed_paths = [
    "config/frozen_protocol.json",
    "config/upstream_v0_24A.json",
    "spec/adapter_source.schema.json",
    "spec/MRK_RIL_1_0_SPEC_PL.md",
    "adapters/formal_reference_d4.json",
    "sealed/formal_opaque_exact.json",
    "sealed/formal_opaque_near_miss.json",
    "adapters/eeg_source.json",
    "adapters/protein_target.json",
    "adapters/water_target.json",
    "src/adapter_compiler.py",
    "src/bisimulation.py",
]
items = {path: sha256_file(ROOT / path) for path in sealed_paths}
seal = {
    "algorithm": "SHA-256",
    "sealed_paths": sealed_paths,
    "items": items,
    "files": [{"path": path, "sha256": items[path]} for path in sealed_paths],
    "protocol_seal": stable_hash(items),
    "unblind_key_excluded": True,
}
write_json(ROOT / "config/protocol_seal.json", seal)
write_text(ROOT / "logs/FREEZE_PROTOCOL.log", f"protocol_seal={seal['protocol_seal']}\nformal_seed=2402\n")
print(seal["protocol_seal"])
