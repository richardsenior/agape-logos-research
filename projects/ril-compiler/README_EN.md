# MRK-RIL - a relational language and adapter compiler

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

MRK-RIL investigates whether different models can share a language of actions while retaining a precise meaning for each operation. The project includes a syntax, interpreter, and adapter compiler that connect this language to specific systems. Its basic actions concern routing, recording changes, and switching representations. Types check whether an operation fits the selected object and its available connections. Similarity between descriptions can therefore be examined through execution and observable consequences.

In a controlled five-state automaton, all 63 tested action sequences were executed correctly. Further checks cover incorrect ports, hidden state renaming, damaged transitions, calibration isolation, and preserved observations after a representation change. These results establish functionality for the tested finite system. The current equivalence checker, however, requires the same number of states and a bijection. It therefore rejects some machines that have identical observable behaviour.

The project's research value lies in making portability claims operational and testable. Historical attempts to transfer a mechanism to EEG, proteins, and a water model did not demonstrate gains over the chosen persistence baseline. Further work should compare minimized automata and evaluate an independent adapter with predefined observables and stronger reference methods. The package provides an executable environment for distinguishing a common descriptive language from an empirically shared mechanism, with both successful checks and failed transfers retained.

## Research status

**Research method / tool.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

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
