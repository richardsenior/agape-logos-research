# Atomic Multiview - recognizing the same element across representations

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Atomic Multiview investigates whether the same object can be recognized through different sets of properties. Its experimental material comprises records for 93 chemical elements, organized into distinct physicochemical representations. Given anonymous records, the model attempts to match entries that refer to the same element. This tests identity across descriptions and addresses a practical integration problem: how can datasets be connected after their shared labels have been removed?

The algorithm learns transformations between representations and evaluates agreement in both directions. It then assigns records one to one. In the reproduced experiment, a final holdout of 20 elements yields matching accuracies of 65%, 70% and 55% for three pairs of views. Reciprocal matching improves two results compared with a directional cost alone. Development, validation and final test records are separated, allowing the evaluation procedure to be inspected.

Electronic configurations and known elemental properties are supplied as inputs. The result therefore concerns recognition and representation matching, rather than deriving atomic structure. A possible application is integrating datasets that describe the same objects through different measurements. Current evidence is limited by the small final holdout and features shared between some views. Repeated splits, missing data, noise and equally tuned reference methods are needed before the size and scope of any practical advantage can be established.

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
