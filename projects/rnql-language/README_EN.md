# RNQL - typed questions and accountable interpretation

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

RNQL studies how a sentence can become an explicitly defined operation: what a question means, which context it requires, and when it can be executed. The project combines a parser for a restricted Polish sublanguage, a grammar specification, typed operators, and profiles of word usage. Its aim is an interpretation process that can be inspected step by step. A proposed meaning rule must satisfy checks against the task and available execution evidence before it is promoted.

The current gate evaluates 12 candidate rules or aliases. None satisfies every condition for promotion: seven receive ROUTE and five receive BLOCK. A controlled English example nevertheless passes parsing, rendering, parsing again, and execution of its explicit operator witness. The public Polish demonstration uses six synthetic sentences. These results establish functionality within the designed language while making the boundary between predefined interpretation and newly supported meaning visible.

The grammatical-profile experiments use annotated syntactic roles and a closed vocabulary. Prime-number encoding provides reversible feature addresses; it does not derive natural meaning from the primes. The research potential concerns transparent links between grammar, context, and action. The next step is a well-defined task family with ambiguity, previously unseen sentences, and a strong lexical baseline, measuring both correct execution and appropriate requests for clarification.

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

**public-polish-demo** (smoke):

```bash
python examples/native_public_demo.py
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
