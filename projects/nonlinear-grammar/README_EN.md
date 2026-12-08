# Nonlinear grammar - inducing and composing transformation rules

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

This project studies how examples of state changes can identify a simple mathematical rule and how that rule can enter a larger library of transformations. Its starting point is a restricted class of small, sparse polynomials with rational coefficients. A rule changes one coordinate using other coordinates, which allows both execution and inversion to be checked. A registry records each rule's origin and composition history. A companion module tests whether local descriptions agree on shared events.

In a controlled example with coefficient 3/7, the system recovered the relevant argument, polynomial degree, and transformation. It predicted all 12 held-out points correctly and inverted all 12 results. These points were excluded from candidate selection. Additional local-to-global checks illustrate why combining local views requires compatible overlaps and information about what each view omits.

The implementation remains a research prototype with a documented composition bug: six of 18 substitution cases fail. A rule classified as new is only unexplained within the available library and search budget; this is not a proof of absolute irreducibility. The next steps are to repair composition, separate selection from evaluation throughout the pipeline, and test noisy observations and unfamiliar overlapping regions. Its scientific potential is the explicit study of how a usable transformation language grows while keeping its limitations inspectable.

## Research status

**Research prototype.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

## Reproduce

Use Python 3.12. Run commands from this project directory in a virtual environment.

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements.txt
```

**quick** (smoke):

```bash
python reproduce.py
```

**local-global** (smoke):

```bash
python independent_local_global.py
```

**full** (reproduce):

```bash
python reproduce.py --full
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
