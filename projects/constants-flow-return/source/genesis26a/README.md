# MRK v0.26A — Genesis 3+1 Arithmetic Meta-Kernel

Zamrożony pakiet bada, czy obecna komórka MRK może zostać skompilowana z relacji arytmetycznych bez wpisania wartości `π`, `e` i `φ`.

## Wynik

```text
32 / 32 gates PASS
19 / 19 unit tests PASS
π/e/φ target literals in generator: none
RH proof: not claimed
full physics derivation: not claimed
```

Główny raport:

- `docs/MRK_GENESIS_3PLUS1_ARITHMETIC_META_KERNEL_AND_PRIME_SPECTRUM_COMPILER_v0.26A.md`

Najważniejsze dodatkowe dokumenty:

- `docs/LINEAGE_AUDIT_GENESIS_PI_E_PHI.md`
- `docs/FORMAL_MODEL.md`
- `docs/CURRENT_RESEARCH_ALIGNMENT.md`

Uruchomienie:

```bash
PYTHONPATH=src python src/run_v026a.py
python -m unittest discover -s tests -v
python src/verify_manifest.py
```
