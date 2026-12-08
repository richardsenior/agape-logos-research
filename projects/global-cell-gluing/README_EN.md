# Local and global - composing a shared structure from parts

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

This project examines how local descriptions can determine a larger object and why relations between parts matter. It uses a controlled mathematical setting: directly counting points on three elliptic curves over finite fields and constructing a description of their combined object. Local memory takes the form of a short recurrence for subsequent counts. Combining the recurrences requires contributions associated with individual parts, pairs, and the full triple. This makes the information needed at the global level explicit.

In a separate forecasting check, parameters were inferred only from the first four local counts for each curve. The resulting model predicted the next three global cardinalities with zero integer error. Coordinate-change checks tested whether the outcome depended on the underlying structure or its representation. An additional counterexample showed that spectral reciprocity alone does not ensure a positive mathematical form.

The package is an executable benchmark of established algebraic constructions. The product rule for global cardinalities is imposed by the generator. Its value lies in making a local-to-global intuition precise: reconstruction requires suitable data, compatibility, and the correct composition rule. Further experiments should distinguish disjoint sums, products, and constructions with dependencies, and identify cases where the available observations do not determine the whole uniquely. The current finite example does not provide a proof concerning the classical Riemann hypothesis.

## Research status

**Computational benchmark.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

## Reproduce

Use Python 3.12. Run commands from this project directory in a virtual environment.

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements.txt
```

**Krótka reprodukcja bramki (smoke, około 31 sekund)** (smoke):

```bash
python reproduce.py
```

**Oryginalna bramka i prognoza wyłącznie z treningu** (reproduce):

```bash
python reproduce.py
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
