# Twin primes - structure, gaps, and memory

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

This project studies prime-number structure through pairs surrounding multiples of six. For 6k−1 and 6k+1, it records two bits indicating primality. A twin-prime pair receives code 11, while two composite endpoints receive code 00; the pair 3 and 5 is a separate exception. Primality is supplied by a sieve. The representation then supports analysis of order, neighbourhoods, and distances between events. The “number DNA” metaphor refers to this recorded structure and the history of transformations applied to it.

Verification covers one million cells and a multilayer selection rule compared with 20 order shuffles. The rising proportion of twin pairs in deeper layers is largely explained by selection itself. This motivates a sharper question: which information remains beyond sieving constraints, local density, and the selection procedure? Retaining gap lengths and range boundaries makes deletion of empty cells reversible.

Sequence experiments are accompanied by checks of mathematical gate models and explicit counterexamples. The suggested analogy with a semiconductor gate remains a hypothesis requiring a defined physical observable and a measured response. Current value lies in reproducible hypothesis testing and accounting for information lost through compression. The next stage should freeze a residual-structure statistic, evaluate new numerical ranges, and compare suitable controls before making predictive or physical claims.

## Research status

**Hypothesis laboratory.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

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

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
