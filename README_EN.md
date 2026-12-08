# Agape Logos - Research Collection

**Memory, order and relations: 16 computational projects with explicit results and limits.**

[www.agapelogos.pl](https://www.agapelogos.pl) · [Polski](README.md) · [English catalogue](docs/CATALOG_EN.md)

The collection covers minimal memory models, system identification and
hysteresis, relational languages, reconstruction from partial observations,
and selected arithmetic and physical benchmarks. Every project includes
source code, Polish and English descriptions, a reproducible entry point,
recorded checks and clear boundaries of interpretation.

**Release 2026.12.08.** Original code and new release material:
**AGPL-3.0-or-later**. Earlier MIT grants and separate third-party terms are
retained where applicable. Read [LICENSE_SCOPE.md](LICENSE_SCOPE.md) and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Public attribution: **Agape Logos**.

## Assessment and website content

- [Separate scientific assessment, Polish PDF](docs/SCIENTIFIC_VALUE_PL.pdf).
- [Editable assessment, Polish Markdown](docs/SCIENTIFIC_VALUE_PL.md).
- [All project descriptions in Polish and English](website/PROJECTS_PL_EN.md).
- [Website material: Markdown, JSON and standalone HTML](website/README.md).

The leading candidates for further research are **Genesis**, **Hysteretic Law
Decoder**, **Dimension Birth Atlas** and **validation on measured dynamics**.
This is a research priority, not a confirmed novelty claim. Other projects
contribute prototypes, executable tools, benchmarks and hypothesis tests.
Known failures and negative results remain visible and reproducible.

## Reproduce a project

Use Python 3.12 in a virtual environment. From the repository root:

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python tools/run_project.py hysteresis-decoder --list
python tools/run_project.py hysteresis-decoder --install --mode reproduce
```

Every `projects/<id>/` folder is self-contained and has its own English README
and license. **Measured Dynamics requires a separate local Silverbox import**:
[instructions](projects/measured-dynamics/external_data/README.md).
Missing data is reported as blocked, never as PASS.

## Verification scope

Specified checks for all 16 projects were rerun on the archived version and
data. Each project has `verification/release-2026-12-08/INDEX.json`.
This establishes repeatability of those checks, not independent replication
on new objects. Full historical campaigns were not all repeated; the exact
scope is recorded per project. A successful runner can reproduce a failure
or a counterexample, including the port-permutation failure of the tomograph
and known composition errors in the nonlinear grammar.

## Add a new project

```bash
python tools/new_project.py new-study --title "Polish title" --title-en "English title"
```

The candidate under `incoming/` includes AGPL and bilingual templates.
Supply actual code, provenance, independent controls, results and limitations.
After scientific review:

```bash
python tools/promote_project.py new-study
python tools/validate_repository.py
python tools/catalog.py --check
python tools/export_packages.py
```

Read [CONTRIBUTING_EN.md](CONTRIBUTING_EN.md) and the
[GitHub guide](docs/GITHUB_UPLOAD.md). Export respects each project's
`PUBLICATION_EXCLUDES.json`, including locally imported measurement data.
GitHub Actions validates structure; a separate workflow runs a selected
project. Local verification is distinct from a GitHub CI run.

## Provenance

[PROVENANCE.json](PROVENANCE.json), [release changes](docs/RELEASE_CHANGES.md)
and `CHECKSUMS.sha256` describe this release. Historical source hashes remain
separate from current release hashes. Research model cores are preserved;
attribution changes inside nested archives necessarily change archive bytes.
Private conversation exports and the private RNQL corpus are excluded.

AI assisted documentation, audit controls and packaging. Evidence and limits
are explicitly recorded; passing a software check does not establish a
universal physical theory or scientific novelty.
