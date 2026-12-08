# Measured Dynamics - evaluating models on experimental data

[Agape Logos](https://www.agapelogos.pl) · [Polski](README.md) · Release 2026-12-08

Measured Dynamics brings the study of memory and dynamical representations to public Silverbox and Cascaded Tanks measurements. It examines how model selection affects predictions of a real system and when the remaining error justifies an additional descriptive variable. A synthetic Bouc-Wen model provides a controlled comparison. Together, these datasets expose methods to both constructed examples and observations whose details are not defined by the project generator.

For Silverbox, a polynomial NARX model using earlier signal values achieves good results. For Cascaded Tanks, the full variant performs worse than a simpler ablation. Both outcomes remain part of the assessment. A separate procedure tests whether residual error supports an additional axis. It declines to introduce one in the unmodified measurements, while injected signals serve as positive controls. Reproduction checks simulate 15 saved models without repeating the complete selection and training process.

The project's value is methodological: it combines successful predictions, unsuccessful transfer and a mechanism for limiting unnecessary model growth. Its claims concern particular datasets and explicit evaluation conditions. Future work should include an independently measured system, long simulation horizons and computational cost. A decisive question is whether greater complexity delivers repeatable improvements beyond the data used to choose the model, and whether those improvements survive changes in forcing and initialization. Reproducing Silverbox requires obtaining its original dataset separately.

## Research status

**Computational benchmark.** The description above states the supported scope and its limits. See [the separate scientific assessment in Polish](SCIENTIFIC_VALUE_PL.md) and [the new reproduction record](verification/release-2026-12-08/INDEX.json). Successful execution means that the specified check was reproduced; this includes known failures and counterexamples. These are reruns on the archived version and data, not independent validation on new objects.

## Reproduce

Use Python 3.12. Run commands from this project directory in a virtual environment.

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements.txt
```

First follow [the Silverbox import instructions](EXTERNAL_DATA_EN.md). The public package omits 17 measurement-bearing files, retaining the code, frozen models, historical prediction tails and aggregate results.

**reproducibility_check** (reproduce):

```bash
python run_checks.py
```

Original READMEs inside `source/` and `history/` describe earlier experiments and claims. Their scope may be narrower in this audited release. Historical hashes identify original inputs; current release hashes are in `CHECKSUMS.sha256` and `PROVENANCE.json`.

## License and attribution

Original code and new release material: **AGPL-3.0-or-later**. Earlier MIT grants and separate data/documentation licenses are retained. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the full [LICENSE](LICENSE).

Public attribution and project website: **Agape Logos**, https://www.agapelogos.pl.
