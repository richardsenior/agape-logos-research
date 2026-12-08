from pathlib import Path
from src.io_utils import read_json

ROOT = Path(__file__).resolve().parent
formal = read_json(ROOT / "results/formal_blind_audit.json")
print("exact:", formal["pre_unblind"]["exact"]["classification"], formal["pre_unblind"]["exact"]["pass"])
print("near_miss:", formal["pre_unblind"]["near_miss"]["classification"], formal["pre_unblind"]["near_miss"]["pass"])
print("unblind_mapping_match:", formal["unblind"]["pass"])
raise SystemExit(0 if formal["pass"] else 1)
