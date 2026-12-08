# Memory Tomograph - reconstructing hidden structure from boundary responses

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Memory Tomograph investigates what can be learned about a system's interior from responses to external stimulation. Inputs and outputs are accessible while internal connections remain hidden. The project studies responses across multiple delays and controlled clamping of selected channels. It uses this information to identify pairs and larger groups, distinguishing passive observation from interventions that change how the system operates.

Within the specified synthetic hierarchy, all 27 evaluated pairings and macrogroupings are recovered, including after port labels are permuted. A separate control reveals a serious weakness in the global classifier: correct classifications fall from 31 out of 31 to 10 out of 31 after relabeling the same ports. Pairing and grouping remain correct. The package retains this counterexample so that local reconstruction and global interpretation can be assessed separately.

The research value lies in testing the limits of identifying hidden structure from behavior. The setup supports comparisons between experimental queries and clarifies when observations contain enough information for reconstruction. Current results concern a constructed hierarchy of eight channels grouped into four pairs and two larger groups. Further work must remove dependence on label and orientation conventions, then test noise, independently generated structures and stronger comparison methods. The resulting evidence will determine whether the approach can support practical identification of partially observed dynamical networks.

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
