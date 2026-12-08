
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from src.protocol import canonical_sha,load_config,tracked_code_manifest,write_json
if __name__=="__main__":
    value={"scope":"local integrity freeze; not independent preregistration",
           "protocol_sha256":canonical_sha(load_config()),
           "tracked_code":tracked_code_manifest()}
    value["seal_sha256"]=canonical_sha(value)
    write_json(ROOT/"config"/"protocol_seal.json",value)
    print(json.dumps(value,indent=2,sort_keys=True))
