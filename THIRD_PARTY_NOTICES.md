# Licencje i materiały zewnętrzne / Licensing and third-party notices

**Agape Logos — wydanie / release 2026-12-08**  
Strona / Website: <https://www.agapelogos.pl>

## Polski

Autorski kod projektów, skrypty obsługujące kolekcję oraz nowe opracowania wydania są udostępniane na **AGPL-3.0-or-later**, z jawnymi wyjątkami dla zachowanych wcześniejszych licencji, cudzych materiałów i danych. Pełny tekst AGPL jest w `LICENSE` oraz w katalogu każdego samodzielnie eksportowanego projektu; [oficjalny tekst GNU](https://www.gnu.org/licenses/agpl-3.0.html).

Wcześniejsze uprawnienia **MIT** pozostają zachowane dla odpowiednich komponentów. Dodanie AGPL do obecnego wydania nie cofa wcześniejszych pozwoleń. Dokumentacja starszych wersji RIL zachowuje swoje **CC BY-SA 4.0**. Publiczna atrybucja właściciela została ujednolicona do **Agape Logos**, <https://www.agapelogos.pl>; oznaczenia cudzych autorów pozostają.

Tabela niżej określa główne wyjątki. Dokładne ścieżki, autorzy, oznaczenia zmian i linki do pełnych warunków znajdują się w samowystarczalnych notkach poszczególnych projektów.

| Projekt i materiał | Zakres | Warunki |
| --- | --- | --- |
| Atomic Multiview — PubChem | `projects/atomic-multiview/source/v026d/data/source/pubchem_periodic_table.csv` | Zachowana tabela faktograficzna 118 × 17; atrybucja PubChem i pochodzenie. Bez przypisania AGPL do źródłowych danych. |
| Measured Dynamics — Cascaded Tanks | Dwa `source/*/data/raw/CascadedTanksFiles.zip` oraz wymienione w notce projektu pliki pomiarowe i ich przekształcenia | CC BY-SA 4.0; Schoukens i Noël; DOI 10.4121/12960104. |
| Measured Dynamics — Silverbox | 17 dokładnie wymienionych w notce projektu plików ZIP/NPZ z pomiarami | Wyłączone z publicznego wydania; import lokalny z kontrolą SHA-256. Jawnej licencji redystrybucji nie znaleziono. |
| Molecular Shape Transfer — S66x8 | `projects/molecular-shape-transfer/source/c9/data/sources/s66x8_2022_selected_new_molecules.json` | Wybrane wiersze Table 1, Santra et al. (2022), CC BY 3.0; DOI 10.1039/D2CP03938A. |
| RIL — EEG Eye State | `projects/ril-compiler/source/v024b/data/EEG_Eye_State.arff` | CC BY 4.0; Oliver Roesler, UCI, DOI 10.24432/C57G7J. |
| RIL — PDB/mmCIF | `source/v024b/data/protein_structures/` i `source/v024b/data/external_holdout/4HHB.cif` wewnątrz projektu RIL | CC0 1.0; atrybucje struktur i cytowania pozostają. |
| RNQL — pojedynczy przykład UD Polish PDB | `projects/rnql-language/source/v003/src/rnql_dependency_induction/data/pdb_official_xcomp_pred_example.conllu` | Skrócony przykład; CC BY-NC-SA 4.0. Pełne korpusy nie są dołączone. |
| QED — Psi4 | Sześć plików `evaluation/source_locks/*.py` w historycznych archiwach 8F/8G zagnieżdżonych w źródłach QED | LGPL-3.0-only; nagłówki The Psi4 Developers i cytowania zachowane. |

### Oficjalne źródła warunków

- **PubChem:** [tabela okresowa](https://pubchem.ncbi.nlm.nih.gov/periodic-table/) i [zasady pobierania danych](https://pubchem.ncbi.nlm.nih.gov/docs/downloads). Sprawdzony plik zawiera zwarte wartości, symbole i etykiety, bez opisów encyklopedycznych. Polityka PubChem nie jest zbiorczą licencją AGPL ani automatycznym przeniesieniem praw deponentów.
- **Cascaded Tanks:** [oficjalny rekord TU/e](https://research.tue.nl/p/en/datasets/cascaded-tanks-benchmark-combining-soft-and-hard-nonlinearities), [strona benchmarku](https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode).
- **Silverbox:** [strona benchmarku](https://www.nonlinearbenchmark.org/benchmarks/silverbox). Publiczny link do pobrania i zalecane cytowanie nie zostały tu przedstawione jako osobna licencja redystrybucji.
- **S66x8:** [oficjalny rekord artykułu RSC](https://pubs.rsc.org/en/content/articlelanding/2022/cp/d2cp03938a), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/legalcode).
- **EEG Eye State:** [UCI](https://archive.ics.uci.edu/dataset/264/eeg+eye+state), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode).
- **PDB:** [zasady wwPDB](https://www.wwpdb.org/about/usage-policies), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode).
- **UD Polish PDB:** [licencja i współtwórcy](https://universaldependencies.org/treebanks/pl_pdb/index.html), [źródłowy przykład](https://universaldependencies.org/pl/dep/xcomp-pred.html), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode).
- **Psi4:** [projekt](https://psicode.org/), [LGPL v3](https://www.gnu.org/licenses/lgpl-3.0.html), [GPL v3](https://www.gnu.org/licenses/gpl-3.0.html). Zachowane nagłówki sześciu plików wskazują wersję 3 bez klauzuli „lub późniejsza”.

Zależności instalowane oddzielnie zachowują licencje swoich autorów. Dane syntetyczne, wyniki pomiarowe i historyczne źródła są opisane zgodnie z rzeczywistym pochodzeniem; licencja kodu nie zmienia rodzaju ani statusu dowodowego danych.

## English

Original project code, collection tools and new release documentation are provided under **AGPL-3.0-or-later**, with explicit exceptions for retained prior grants, third-party material and data. A full AGPL text is included in `LICENSE` and in every independently exported project; see the [official GNU text](https://www.gnu.org/licenses/agpl-3.0.html).

Earlier **MIT** grants for legacy components remain valid; adding AGPL does not withdraw those permissions. Earlier RIL documentation retains **CC BY-SA 4.0**. The owner is publicly credited as **Agape Logos**, <https://www.agapelogos.pl>, while other authors' notices remain.

The scope table above identifies the relevant material; self-contained project notices below give exact paths and detailed attribution in both languages. Specifically:

- **PubChem:** the retained CSV is a compact 118-record, 17-column factual table, not copied encyclopedia prose. It retains PubChem attribution and provenance; no new AGPL grant is asserted for underlying source data. PubChem's policies refer to contributor-specific conditions.
- **Cascaded Tanks:** original archives and included measurement transformations retain **CC BY-SA 4.0**, with Schoukens and Noël attribution and DOI `10.4121/12960104`. The exact file list is in the Measured Dynamics notice.
- **Silverbox:** the **17 exact ZIP/NPZ paths** listed in that project's notice are excluded from this public distribution. A hash-checked local import restores measured inputs. No explicit redistribution license was found in the inspected official sources, so none is invented here. Code, frozen model parameters and aggregate experimental results remain included.
- **S66x8:** selected numerical rows from Santra et al. (2022), DOI `10.1039/D2CP03938A`, retain **CC BY 3.0** attribution. Selection and transcription to JSON are identified as modifications.
- **EEG Eye State:** Oliver Roesler's UCI dataset, DOI `10.24432/C57G7J`, remains **CC BY 4.0**.
- **PDB/mmCIF:** structure data remain **CC0 1.0**, with structure authors and scientific citations retained inside the files.
- **UD Polish PDB:** one shortened documentation fixture remains **CC BY-NC-SA 4.0**. The adjacent synthetic fixtures are project material; full external corpora are not bundled.
- **Psi4:** six database-source copies inside nested QED archives retain **LGPL-3.0-only** and The Psi4 Developers notices. The original headers specify version 3 without an “or later” clause.

Official dataset, policy and license links are listed above. Separately installed software dependencies retain their own licenses. Licensing code does not change the provenance or evidential status of any dataset.

## Notki poszczególnych projektów / Self-contained project notices

Ścieżki poniżej dotyczą głównego repozytorium. W samodzielnej paczce odpowiedni plik znajduje się w katalogu głównym projektu. / The paths below refer to the collection repository. Each standalone package places its notice at the project root.

| Projekt / Project | Notka / Notice |
| --- | --- |
| `atomic-multiview` | [PL / EN](projects/atomic-multiview/THIRD_PARTY_NOTICES.md) |
| `boundary-memory-tomograph` | [PL / EN](projects/boundary-memory-tomograph/THIRD_PARTY_NOTICES.md) |
| `constants-flow-return` | [PL / EN](projects/constants-flow-return/THIRD_PARTY_NOTICES.md) |
| `dimension-birth` | [PL / EN](projects/dimension-birth/THIRD_PARTY_NOTICES.md) |
| `genesis-memory` | [PL / EN](projects/genesis-memory/THIRD_PARTY_NOTICES.md) |
| `global-cell-gluing` | [PL / EN](projects/global-cell-gluing/THIRD_PARTY_NOTICES.md) |
| `hysteresis-decoder` | [PL / EN](projects/hysteresis-decoder/THIRD_PARTY_NOTICES.md) |
| `measured-dynamics` | [PL / EN](projects/measured-dynamics/THIRD_PARTY_NOTICES.md) |
| `molecular-shape-transfer` | [PL / EN](projects/molecular-shape-transfer/THIRD_PARTY_NOTICES.md) |
| `nonlinear-grammar` | [PL / EN](projects/nonlinear-grammar/THIRD_PARTY_NOTICES.md) |
| `prime-pair-memory` | [PL / EN](projects/prime-pair-memory/THIRD_PARTY_NOTICES.md) |
| `qed-one-loop` | [PL / EN](projects/qed-one-loop/THIRD_PARTY_NOTICES.md) |
| `relational-streams` | [PL / EN](projects/relational-streams/THIRD_PARTY_NOTICES.md) |
| `ril-compiler` | [PL / EN](projects/ril-compiler/THIRD_PARTY_NOTICES.md) |
| `rnql-developmental` | [PL / EN](projects/rnql-developmental/THIRD_PARTY_NOTICES.md) |
| `rnql-language` | [PL / EN](projects/rnql-language/THIRD_PARTY_NOTICES.md) |
