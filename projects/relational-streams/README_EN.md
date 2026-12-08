# Relational streams - recovering structure from events

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

How much of a system's structure can be recovered from sequences of observations? This project analyses sessions of events to reconstruct a transition graph, a specified discrete geometry, and stable loops. It also examines the transport of a single bit: how a binary attribute changes while the system is traversed. The algorithm receives state identifiers, session boundaries, and paired bit values, but no explicit graph or labels identifying session types.

Re-running the evaluator reproduces the predictions for all 24 archived synthetic worlds byte for byte. Interventions in one controlled world help identify what the method uses. A consistent renaming of states preserves the result. Shuffling event order destroys the stable relation. Shuffling only the bits preserves the recovered geometry but removes reliable bit transport. These controls distinguish the recovery of transitions from the recovery of information carried along a path.

All tested worlds nevertheless come from one designed generator family. Persistent state identity across sessions is another important input: the system is given mutually consistent identifiers. Further evaluation should use independent generators, continuous observations without ready-made labels, and strong transition-model baselines. The research value is a testable account of which relational properties depend on order, naming, and paired information. It does not yet establish equivalent reconstruction from unrestricted real-world signals.

## Research status

**Computational benchmark.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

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

**full** (reproduce):

```bash
python reproduce.py --full
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
