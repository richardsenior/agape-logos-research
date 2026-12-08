# Molecular Shape Transfer - transferring interaction curves between molecules

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Molecular Shape Transfer tests whether an interaction energy curve can be transferred between molecular pairs after rescaling. A water dimer supplies the reference shape. Its normalized curve is used to predict energies in other systems, exploring how much structure different interactions share. The algorithm is small and transparent, making both its successful behavior and its limitations directly inspectable.

The model receives the target system's equilibrium energy and corresponding distance. It then predicts the remaining curve shape from those anchors. Evaluation uses S66x8 reference calculations from quantum chemistry. For five selected systems with hydrogen bonds, mean relative absolute error is approximately 1.9%. Across all 12 new or stress systems, the mean increases to approximately 14.2%, with substantially larger errors for some dispersion interactions. These results show that transfer quality depends strongly on the interaction family.

The project can serve as a compact benchmark for transferring information between related molecular systems. Its task is shape prediction with supplied anchors, so it does not calculate the complete energy surface from first principles. Further work should cover the full reference collection, hold out entire molecular families and evaluate energy derivatives associated with forces. Comparisons must receive the same input information. The key question is how much predictive value remains once target anchors and family selection are accounted for.

## Research status

**Research method / tool.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

## Reproduce

Use Python 3.12. Run commands from this project directory in a virtual environment.

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements.txt
```

**reproducibility_check** (reproduce):

```bash
python run_checks.py
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
