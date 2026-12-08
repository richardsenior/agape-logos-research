# Hysteretic Law Decoder - predicting systems with memory

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Hysteretic Law Decoder studies systems whose response depends on both the current input and the path taken to reach it. The same forcing value can produce different outputs because earlier changes leave a memory. The project uses that history to predict subsequent behavior. Its model separates a discrete trajectory, a continuous state and learned weights. Components can be disabled independently to measure their contribution to prediction quality.

Experiments cover five synthetic worlds, trained separately, with 60 forecasts in total. Reproduction checks also repair a comparison model that originally omitted an intercept. After this correction, the full model still performs better in 52 cases, although the advantage is much smaller than the original comparison suggested. These controls distinguish the benefit of the complete representation from the effect of individual mechanisms.

Forecasts assume that future forcing is known: the task is to predict the response to a specified input. Current evidence concerns artificial data and worlds on which the model has already been trained. The project is a prototype for identifying dynamics, with possible applications in signal analysis and control. Its next step is a frozen evaluation on a new measured system and new forcing patterns. Strong reference methods with the same data and tuning budgets are needed to determine when the additional memory representation provides a practical advantage.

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
