# Genesis - how the order of actions becomes memory

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Genesis investigates how a minimal system can retain information about the order of events. It begins with two binary coordinates and an additional memory bit. The project asks when applying the same actions in a different order changes the outcome, and how much memory writing this ability requires. Because the model is small, the entire specified class of rules can be examined rather than a few selected examples.

The exhaustive search covers 512 rules. Six rules achieve the lowest writing cost while satisfying the imposed conditions and preserving order dependence. They belong to D4, the known symmetry group of a square. A second experiment studies two coupled registers with shared memory. Cutting their connection, transplanting a state and checking the direction of influence reveal which intermediate component carries the effect. Symbolic calculations and exact checks of 625 states support these results.

The project offers a transparent framework for studying minimal computational memory. Its conclusions are conditional on binary states, central memory, the coupling scheme and a particular cost measure. They do not establish a physical origin of particles. Future work will test larger state alphabets, alternative writing costs and independently selected coupling perturbations to distinguish robust relationships from consequences of the chosen construction.

## Research status

**Research prototype.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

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
