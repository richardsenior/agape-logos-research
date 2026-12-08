
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from src.measured_data import prepare_all
from src.protocol import load_config
if __name__=="__main__":
    print(json.dumps(prepare_all(load_config()),indent=2,sort_keys=True))
