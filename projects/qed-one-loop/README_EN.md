# QED One-Loop - auditing numerical quantum electrodynamics

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

QED One-Loop is a numerical demonstrator of the one-loop correction to the interaction between an electron and a photon. It uses standard quantum electrodynamics and Dirac algebra to examine whether the calculation respects the required mathematical relations. The aim is to establish a transparent reference for experiments with information representation. A central question concerns which properties survive a change of description and which change when part of the information is discarded.

The reproduced calculation evaluates the integral at 38,016 quadrature points. Checks cover the Ward identity, transversality, and reconstruction in a basis of eight tensors. Small residuals support the internal consistency of this implementation under its chosen numerical and regulator settings. A separate experiment shows how removing one information channel reduces the observed rank from eight to seven. Restoring that channel recovers the full rank.

The package also retains a negative result for a proposed connection between model layers and zeta zeros: their canonical ordering did not outperform the compared assignments. Its scientific value lies in reproducible calculations and explicit limits on interpretation. The project is a computational benchmark within an assumed physical theory. Further work should compare an independent implementation and analytical results, and examine convergence and regulator dependence before advancing new physical claims.

## Research status

**Computational benchmark.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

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
