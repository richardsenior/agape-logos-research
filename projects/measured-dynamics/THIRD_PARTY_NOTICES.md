# Licencje i materiały zewnętrzne / Licensing and third-party notices

**Projekt / Project:** `measured-dynamics`  
**Wydanie / Release:** 2026-12-08  
**Agape Logos:** <https://www.agapelogos.pl>

## Polski

Autorski kod projektu oraz nowe skrypty i opracowania tego wydania są udostępniane na **GNU Affero General Public License, wersja 3 lub późniejsza (AGPL-3.0-or-later)**, z wyjątkami wskazanymi poniżej. Pełny tekst znajduje się w `LICENSE`; [wersja oficjalna GNU](https://www.gnu.org/licenses/agpl-3.0.html).

Atrybucja właściciela używa publicznej nazwy **Agape Logos** i adresu <https://www.agapelogos.pl>. Zachowano oznaczenia innych autorów i współtwórców. Licencje zewnętrznych bibliotek instalowanych jako zależności pozostają odrębne; dodanie AGPL do projektu nie zmienia ich warunków.

W źródłach tego projektu nie znaleziono wcześniejszego odrębnego pozwolenia MIT; obecne wydanie nadaje AGPL autorskiemu kodowi.

### Cascaded Tanks — dołączone pomiary

Dane są zachowane jako oddzielnie licencjonowany materiał. Oficjalny rekord instytucjonalny: [Cascaded Tanks Benchmark Combining Soft and Hard Nonlinearities, TU/e](https://research.tue.nl/p/en/datasets/cascaded-tanks-benchmark-combining-soft-and-hard-nonlinearities). Podaje **CC BY-SA 4.0**; [tekst licencji](https://creativecommons.org/licenses/by-sa/4.0/legalcode).

Atrybucja danych: **M. Schoukens, J.P. Noël (2020)**, *Cascaded Tanks Benchmark Combining Soft and Hard Nonlinearities*, 4TU.ResearchData, DOI [10.4121/12960104](https://doi.org/10.4121/12960104). [Oficjalna strona benchmarku](https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks) wskazuje również P. Mattssona i T. Wigrena oraz zaleca cytowanie: M. Schoukens, J.P. Noël, *Three Benchmarks Addressing Open Challenges in Nonlinear System Identification*, IFAC 2017, DOI [10.1016/j.ifacol.2017.08.071](https://doi.org/10.1016/j.ifacol.2017.08.071).

**Dołączone pliki pomiarowe i ich pochodne:**

- `source/benchmark04/data/raw/CascadedTanksFiles.zip`
- `source/benchmark04/results/predictions/cascaded_tanks__test__mechanism_ablation.npz`
- `source/benchmark04/results/predictions/cascaded_tanks__test__mrk_final.npz`
- `source/benchmark04/results/predictions/cascaded_tanks__test__port_only.npz`
- `source/floor08a/data/raw/CascadedTanksFiles.zip`
- `source/floor08a/data/splits/cascaded_tanks_development_windows.npz`
- `source/floor08a/data/splits/cascaded_tanks_holdout_sequence.npz`
- `source/floor08a/data/splits/cascaded_tanks_holdout_windows.npz`
- `source/floor08a/data/splits/cascaded_tanks_series.npz`
- `source/floor08a/results/tanks_depth2_free_run.npz`

Archiwa `CascadedTanksFiles.zip` zachowano bez zmian. Pliki NPZ są przekształceniami projektu: podziałami, oknami lub zestawieniami pomiaru z prognozą. Źródłowe pomiary i ich dołączone przekształcenia zachowują CC BY-SA 4.0. Oprogramowanie przygotowujące i analizujące te dane pozostaje w opisanym wyżej zakresie AGPL.

### Silverbox — dane pobierane osobno

[Oficjalna strona Silverbox](https://www.nonlinearbenchmark.org/benchmarks/silverbox) udostępnia pliki do pobrania i wskazuje cytowanie. W sprawdzonym README archiwum, na stronie oraz w [disclaimerze](https://www.nonlinearbenchmark.org/disclaimer) nie znaleziono jawnego tekstu licencji zezwalającej na ponowną publikację całego zbioru. **Nie przypisano danych Silverbox do AGPL, MIT ani Creative Commons.**

Dlatego następujących **17 plików nie dołączono do publicznego wydania**; mogą zostać przywrócone lokalnie zgodnie z instrukcją importu w README:

- `source/benchmark04/data/raw/SilverboxFiles.zip`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_full__mechanism_ablation.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_full__mrk_final.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_full__port_only.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_no_extrapolation__mechanism_ablation.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_no_extrapolation__mrk_final.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_arrow_no_extrapolation__port_only.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_multisine__mechanism_ablation.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_multisine__mrk_final.npz`
- `source/benchmark04/results/predictions/silverbox__silverbox_test_multisine__port_only.npz`
- `source/floor08a/data/raw/SilverboxFiles.zip`
- `source/floor08a/data/splits/silverbox_arrow_blocks.npz`
- `source/floor08a/data/splits/silverbox_development_windows.npz`
- `source/floor08a/data/splits/silverbox_schroeder_sequence.npz`
- `source/floor08a/data/splits/silverbox_schroeder_windows.npz`
- `source/floor08a/data/splits/silverbox_snls_sequence.npz`
- `source/floor08a/data/splits/silverbox_snls_windows.npz`

Źródłowy ZIP użyty w badaniu: SHA-256 `2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c`. Import sprawdza zamrożony plik; nie udziela nowej licencji do danych. Kod, zamrożone modele, zagregowane metryki i opisy eksperymentów pozostają w paczce.

Cytowanie źródła: **T. Wigren, J. Schoukens (2013)**, *Three free data sets for development and benchmarking in nonlinear system identification*, European Control Conference, pp. 2933–2938, DOI [10.23919/ECC.2013.6669201](https://doi.org/10.23919/ECC.2013.6669201).

### Kontrola Bouc–Wena

Syntetyczne wejścia Bouc–Wena powstają z kodu projektu. Nie stanowią kopii oficjalnego zewnętrznego zbioru pomiarowego.

## English

Original project code and new release scripts and written material are provided under the **GNU Affero General Public License, version 3 or any later version (AGPL-3.0-or-later)**, subject to the exceptions below. The full text is in `LICENSE`; see the [official GNU version](https://www.gnu.org/licenses/agpl-3.0.html).

The owner is publicly credited as **Agape Logos**, <https://www.agapelogos.pl>. Other authors' and contributors' notices are retained. External libraries installed as dependencies retain their own licenses; the project's AGPL grant does not change those terms.

No earlier separate MIT grant was identified in this project source. This release licenses the original project code under AGPL.

### Cascaded Tanks — included measurements

The [official TU/e dataset record](https://research.tue.nl/p/en/datasets/cascaded-tanks-benchmark-combining-soft-and-hard-nonlinearities) specifies **CC BY-SA 4.0**; [legal code](https://creativecommons.org/licenses/by-sa/4.0/legalcode).

Data attribution: **M. Schoukens and J.P. Noël (2020)**, *Cascaded Tanks Benchmark Combining Soft and Hard Nonlinearities*, 4TU.ResearchData, DOI [10.4121/12960104](https://doi.org/10.4121/12960104). The [official benchmark page](https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks) also acknowledges P. Mattsson and T. Wigren and requests the IFAC benchmark citation listed above.

**Exact scope:** the Cascaded Tanks file list in the Polish section above. The two original ZIP archives remain unmodified. The NPZ files contain project preprocessing: splits, windows, or measurements paired with predictions. Source measurements and included transformations retain CC BY-SA 4.0; the preparation and analysis code falls under the original-code AGPL grant.

### Silverbox — obtain measurements separately

The [official Silverbox page](https://www.nonlinearbenchmark.org/benchmarks/silverbox) provides downloads and requests citation. No explicit license authorizing republication of the complete dataset was found in the inspected archive README, landing page or [disclaimer](https://www.nonlinearbenchmark.org/disclaimer). **This release does not assign AGPL, MIT or a Creative Commons license to Silverbox measurements.**

The **17 exact paths listed above** are therefore excluded from this public release. The project's README explains how to restore the original inputs locally with a SHA-256 check. Importing does not grant a new data license. Original code, frozen model parameters, aggregate metrics and experiment reports remain included. The source ZIP hash is recorded above.

Requested source citation: **T. Wigren and J. Schoukens (2013)**, *Three free data sets for development and benchmarking in nonlinear system identification*, ECC, pp. 2933–2938, DOI [10.23919/ECC.2013.6669201](https://doi.org/10.23919/ECC.2013.6669201).

### Bouc–Wen control

The synthetic Bouc–Wen inputs are generated by project code; they are not copies of an external measured dataset.
