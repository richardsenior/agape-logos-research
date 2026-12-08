# RNQL Developmental - learning actions in context

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

RNQL Developmental studies how actions can be identified from movement traces and state changes. Context is central: an apparently similar relation may produce different consequences depending on the starting point or preceding actions. The project contains two experimental branches. One recognises gestures in a synthetic world with 625 states; the other constructs a partial atlas in which a common reference point need not exist. Both examine when an additional description of state becomes necessary.

Re-running the complete frozen version 0.9 experiment reproduces its entire result object, including 71 transitions, 142 endpoint states, and six cases without a common centre. This establishes reproducibility for that world and protocol. The construction nevertheless assumes a restricted model family: primitive periods are drawn from 3, 4, and 5, and the relation-splitting scheme is predefined.

The scientific question is whether adding context improves prediction of action outcomes and separates cases that otherwise appear identical. Transfer to measured data remains unverified. The accompanying sound recording is generated from the model, not an independent physiological measurement. Further work should introduce different periods and geometry, compare classical state models, and test unseen future trajectories. Such experiments would distinguish useful predictive memory from a representation that mainly recovers the assumptions built into its generator.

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

**full-v009** (reproduce):

```bash
python reproduce.py --full --version 0.9
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
