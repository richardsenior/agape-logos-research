# K124.C9 — true new-molecule benchmark acquisition / frozen atlas test

## Status

```text
K124.C9 = PASS as external new-molecule radial/tail shape witness
K124.C9 = PARTIAL / OPEN as full arbitrary-molecule chemistry predictor
```

C9 freezes the chemistry atlas roles from C7 and tests whether the water-dimer radial/tail shape can transfer to new molecules from the S66x8 benchmark table.

This is not a full new-molecule force field. It is a shape-level witness: the frozen water-dimer radial form is scaled by each new molecule's equilibrium dissociation energy at `1.00 r_e`, and all other separation points are held out.

## External source

Selected rows are copied from the 2022 RSC/PCCP S66x8 sterling-silver reference table:

```text
Santra, Semidalas, Mehta, Karton, Martin, PCCP 2022, DOI 10.1039/D2CP03938A
Table 1: S66x8 dissociation energies at 0.90, 0.95, 1.00, 1.05, 1.10, 1.25, 1.50, 2.00 r_e.
```

Runtime source is JSON, not legacy CSV:

```text
data/sources/s66x8_2022_selected_new_molecules.json
```

## Frozen rule

Anchor:

```text
Water-Water
```

Frozen shape:

```text
shape_i = E_water-water(r_i) / E_water-water(1.00 r_e)
```

Prediction for a holdout dimer `M`:

```text
E_pred_M(r_i) = E_M(1.00 r_e) * shape_i
```

Evaluation excludes the anchor point `1.00 r_e`.

## Results

Summary:

```text
system_count:                 13
new_or_stress_holdout_count:  12
hbond_holdout_count:           5
hbond_pass_count:              5 / 5
hbond_mean_relative_mae:       0.01892858485
hbond_mean_corr:               0.99932662398
stress_expected_fail_count:    3
overall_mean_relative_mae:     0.14220288453
```

Hydrogen-bond holdouts transferred well:

```text
Water-MeOH       relative MAE 0.00341, corr 0.99998
Water-MeNH2      relative MAE 0.00724, corr 0.99988
MeOH-MeOH        relative MAE 0.01192, corr 0.99948
MeNH2-MeNH2      relative MAE 0.06148, corr 0.99766
MeNH2-Water      relative MAE 0.01059, corr 0.99963
```

Non-hydrogen-bond families are informative stress tests, not failures of the hbond chart:

```text
Benzene-Benzene pi   relative MAE 0.54445 → different island needed
Benzene-Ethene       relative MAE 0.57963 → different island needed
Benzene-Cyclopentane relative MAE 0.21335 → different island needed
```

Mixed influence cases partially transfer:

```text
Benzene-Water   relative MAE 0.06288
Ethyne-Water    relative MAE 0.02261
MeNH2-Pyridine  relative MAE 0.04782
```

## Interpretation

C9 says:

```text
Water-dimer C7 chart transfers well across hydrogen-bonded S66x8 dimers.
It does not transfer cleanly to pi-stacking and dispersion islands.
```

That is exactly the RH lesson applied to chemistry:

```text
shared law does not mean one chart.
shared law + local chart atlas is needed.
```

So chemistry now has three layers:

```text
C7 frozen chemistry atlas:
  force chart, tail chart, frontier chart

C8 second witness:
  water isotopologue / mass-tensor transfer

C9 external new-molecule shape witness:
  S66x8 hydrogen-bond transfer + stress failure on pi/dispersion islands
```

## Claim boundary

PASS:

```text
- acquired external S66x8 new-molecule witness;
- no legacy CSV runtime source;
- frozen water-dimer shape transfers across hbond new molecules;
- pi/dispersion cases correctly reveal need for new local charts.
```

PARTIAL / OPEN:

```text
- not full arbitrary-molecule force-field;
- uses one-point equilibrium scaling for each new molecule;
- does not generate molecule-specific K42/K72 faces for arbitrary dimers;
- pi/dispersion islands need their own frozen charts.
```

## Next technical step

```text
K124.C10 — chemistry multi-island S66x8 atlas expansion
```

Freeze additional charts for:

```text
hydrogen-bond island
pi-stacking island
London dispersion island
mixed influence island
```

and test each island by leave-family-out or leave-dimer-out splits.
