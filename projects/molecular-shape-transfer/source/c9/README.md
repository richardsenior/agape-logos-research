# K124.C9 — true new-molecule benchmark acquisition / frozen atlas test

Zero-CSV chemistry benchmark module. It uses a frozen C7 water-dimer atlas shape and tests it on new S66x8 dimers from the 2022 RSC/PCCP S66x8 reference table.

Important claim boundary:

- This is a true new-molecule **external shape witness** for radial/tail behavior.
- This is not a full new-molecule force field, because the C7 atlas does not yet generate molecule-specific K42/K72 faces for arbitrary dimers.
- Legacy CSV files are not used as runtime source.

Run:

```bash
python scripts/run_k124_c9.py --output data/outputs/k124_c9_strict
python scripts/audit_no_csv_sources.py
pytest -q tests/test_k124_c9.py
```
