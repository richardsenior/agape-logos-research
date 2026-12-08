# Dimension Birth Atlas - when a signal needs another dimension

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Dimension Birth Atlas asks how many independent rhythms are present in an observed signal. Several visible frequencies may originate from a single process as harmonics of its fundamental rhythm. The project seeks to distinguish that situation from an additional, independent phase. Here, the birth of a dimension means expanding the model needed to describe the data. It addresses a practical question: how can hidden components be inferred from a limited observation?

The method examines unexplained residuals, checks consistency between local representations and evaluates predictions on a reserved part of the signal. It also accounts for harmonic relationships. In repeated synthetic experiments, it retains one dimension for shared harmonics and identifies two dimensions for a quasiperiodic pair. The package includes mathematical controls and software tests. Ambiguous cases can remain unresolved instead of forcing a confident answer.

Its potential contribution is an explicit decision procedure for adding a component or improving the description of an existing one. Current evidence covers a limited family of generated signals. Four independent phases mixed into one channel remain unresolved. The next stage requires real observations, closely spaced frequencies, noise and comparisons with standard analysis methods under the same observation budget. Those tests will establish whether the approach offers a useful advantage in practical dynamical identification.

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
