# Next step — two-pillar release package, then third pillar

## Goal

Prepare a clean open-code / open-knowledge release for the two reconstructed pillars:

```text
Pillar 1: RH / Xi / BBP-FIBO atlas
Pillar 2: Chemistry / water-dimer / S66x8 / isotopologue witnesses
```

Then move to the third pillar:

```text
Pillar 3: Protein / body-word / torsion / guarded relaxation
```

## Why now

RH is ready as a numerical self-contained module, not as an analytic RH proof.

Chemistry is ready as a zero-CSV multi-chart module with:

```text
K42 → K72 exact faces
C7 frozen multi-chart atlas
C8 isotopologue second witness
C9 S66x8 new-molecule shape witness
```

Both have clear claim boundaries and no longer rely on legacy CSV as runtime source.

## Release package structure

```text
agape-two-pillar-open/
├── README.md
├── LICENSE
├── pyproject.toml
├── src/agape/
│   ├── core/
│   ├── rh/
│   ├── chemistry/
│   └── io/
├── configs/
│   ├── rh/
│   └── chemistry/
├── data/sources/
│   ├── rh/
│   └── chemistry/
├── scripts/
│   ├── run_rh_xi_bridge.py
│   ├── run_chemistry_c7.py
│   ├── run_chemistry_c8.py
│   └── run_chemistry_c9.py
├── tests/
├── reports/
└── docs/
```

## Source-only rule

```text
No legacy CSV as runtime source.
CSV may exist only as output or archive-witness validation.
```

## RH contents to include

Minimal RH release bundle:

```text
K124.17 source-only
K125.6 source-only
```

Core status:

```text
numerical module: ready
analytic proof: open
open gaps: kernel provenance, all-n theorem, off-line exclusion
```

## Chemistry contents to include

Minimal chemistry release bundle:

```text
K124.C7 source-only
K124.C8 source-only
K124.C9 source-only
```

Core status:

```text
zero-CSV module: ready
new-molecule hbond shape witness: pass
pi/dispersion chart expansion: open
```

## Quality gates

Release must pass:

```text
pytest -q
python scripts/audit_no_csv_sources.py
python scripts/run_rh_xi_bridge.py --smoke
python scripts/run_chemistry_c7.py --smoke
python scripts/run_chemistry_c8.py --smoke
python scripts/run_chemistry_c9.py --smoke
```

## Documentation package

Add docs:

```text
1_RH_NUMERICAL_MODULE_NOT_PROOF.md
2_CHEMISTRY_MULTI_CHART_ATLAS.md
3_SHARED_CORE_LAW.md
4_CLAIM_BOUNDARIES.md
5_HOW_TO_EXTEND_TO_PROTEINS.md
```

## Move to third pillar

Start third pillar as:

```text
K124.P1 — protein raw-window / torsion source inventory
```

Tasks:

```text
1. locate K43–K60 body-word source modules;
2. locate K73/K81/K82 benchmark tables and raw PDB-like fragments;
3. decide whether full PDB/mmCIF acquisition is needed;
4. build no-CSV protein window object:
   PDB/mmCIF or fragment → window → method → torsion/RMSD/collapse;
5. reconstruct body-safe selector as local chart.
```

## Expected protein path

```text
K124.P1 inventory
K124.P2 torsion/window generator
K124.P3 method replay without CSV
K124.P4 body-safe selector
K124.P5 leave-protein-out holdout
K124.P6 protein release module
```

## Philosophical summary

The two-pillar release should show:

```text
one law of legal return
many local bodies/charts
no hidden CSV-worlds
clear witnesses
clear open gaps
```

Then proteins become the third test of the same law in a real body/torsion setting.
