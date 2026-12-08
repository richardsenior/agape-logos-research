# FLOW-RETURN-LIFT - mathematical constants, return and memory

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

FLOW-RETURN-LIFT explores relationships between flow, return to an earlier state and the memory needed for prediction. It asks how familiar mathematical constants and functions arise in simple computational processes. Separate constructions approach e, pi, the golden ratio, sine and cosine without inserting their decimal expansions into the generators. The results follow from specified rules for composing increments, rotating states and updating recurrent memory.

Reproduction checks examine convergence, numerical resolution and clock normalization. They also test which components actually influence the outputs. Replacing the scalar FLOW readout leaves RETURN and LIFT unchanged in one implementation. This intervention helps identify which relationships are causal within the code and which follow from an architecture chosen beforehand. Changing the clock alters the measured return time, making the role of normalization explicit.

The project also distinguishes stored memory, active memory and memory required for prediction. Its scientific value lies in executable constructions and tests that expose their assumptions. The conclusions depend on the algebra, metric, clock and permitted update rules; they do not establish that memory and order alone uniquely determine every constant. The next step is a single frozen mechanism in which retained history affects subsequent flow, followed by interventions on order, timing and representation to test the robustness of its behavior.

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
