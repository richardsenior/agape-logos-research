
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bbp_mrk_dna_bridge_v0_01.py

Bridge between:
- BBP hex snapshots of pi (base-16 observer),
- ternary trajectory coding (3-plane itinerary),
- DNA codons / MRK SU(2) genes.

Main ideas:
1) 3 hex digits = 12 bits = 6 DNA bases = 2 codons.
2) width-6 ternary state = 6-step itinerary over 3 planes.
"""

from __future__ import annotations
import math
from pathlib import Path
from collections import Counter
from typing import List, Dict

BASE4 = ['A','C','G','T']

def _series(j: int, n: int) -> float:
    s = 0.0
    for k in range(n + 1):
        r = 8 * k + j
        s = (s + pow(16, n - k, r) / r) % 1.0
    t = 0.0
    k = n + 1
    while True:
        new = 16.0 ** (n - k) / (8 * k + j)
        if abs(new) < 1e-17:
            break
        t += new
        k += 1
    return s + t

def pi_hex_digit(n: int) -> str:
    x = 4 * _series(1, n) - 2 * _series(4, n) - _series(5, n) - _series(6, n)
    x = x - math.floor(x)
    return "0123456789ABCDEF"[int(16 * x)]

def pi_hex_chunk(start: int, length: int) -> str:
    return ''.join(pi_hex_digit(start + i) for i in range(length))

def hex_to_dna(hexs: str) -> str:
    bits = ''.join(f"{int(ch,16):04b}" for ch in hexs)
    return ''.join(BASE4[int(bits[i:i+2], 2)] for i in range(0, len(bits), 2))

def bbp_snapshot_to_two_codons(start: int) -> Dict[str, str]:
    hex3 = pi_hex_chunk(start, 3)
    dna6 = hex_to_dna(hex3)
    return {
        "start": start,
        "hex3": hex3,
        "dna6": dna6,
        "codon1": dna6[:3],
        "codon2": dna6[3:],
    }

def int_to_base(n: int, b: int, width: int) -> List[int]:
    digs = []
    for _ in range(width):
        digs.append(n % b)
        n //= b
    return digs[::-1]

def ternary_itinerary(index: int, width: int = 6) -> List[int]:
    return int_to_base(index, 3, width)

def plane_name(t: int) -> str:
    return ["bright", "dark", "bridge"][t]

if __name__ == "__main__":
    out = Path("/mnt/data")
    rows = [bbp_snapshot_to_two_codons(i) for i in range(16)]
    import pandas as pd
    pd.DataFrame(rows).to_csv(out / "bbp_snapshot_examples.csv", index=False)
    rows2 = [{"index": i, "ternary6": ''.join(map(str, ternary_itinerary(i, 6)))} for i in range(16)]
    pd.DataFrame(rows2).to_csv(out / "ternary_itinerary_examples.csv", index=False)
    print("saved examples")
