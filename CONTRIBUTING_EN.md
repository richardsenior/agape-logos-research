# Contributing research

The collection grows through clear questions, executable models or proofs,
meaningful controls and explicit limitations. A well-documented negative
result is welcome.

## Create and review a candidate

```bash
python tools/new_project.py new-study --title "Polish title" --title-en "English title"
```

The template under `incoming/` contains the full AGPL license, Polish and
English READMEs, provenance, metadata and third-party notices. Write about
200 words per language describing the question, method, actual evidence,
limits and next test. Keep `not_run` until the experiment is performed.

Supply actual code and a runnable command in PROJECT.json. Record data
provenance, versions and hashes. Distinguish model selection from an untouched
test. Include a suitable baseline, ablation, intervention or counterexample.
For a proof, state assumptions and every remaining proof obligation.

Every claim has an epistemic status and evidence file. Do not equate finite
testing with a universal theorem or metaphorical similarity with a validated
cross-domain mapping. Review the content before registration:

```bash
python tools/promote_project.py new-study
python tools/validate_repository.py
python tools/catalog.py --check
python tools/export_packages.py
```

Registration validates package structure; it does not certify scientific
novelty. New versions must record the changed question, model, data, metric,
fresh result and known failures without overwriting earlier meanings.

## Licensing and publication

Contributions to original collection code are offered under AGPL-3.0-or-later.
Only contribute material for which you can grant the stated permissions.
Third-party licenses and attribution remain separate. Use
PUBLICATION_EXCLUDES.json and a reproducible local import for files that must
not be redistributed. Do not include private conversation exports, passwords
or access tokens.

Public project attribution: Agape Logos, https://www.agapelogos.pl.
