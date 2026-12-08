# Licencje i materiały zewnętrzne / Licensing and third-party notices

**Projekt / Project:** `rnql-language`  
**Wydanie / Release:** 2026-12-08  
**Agape Logos:** <https://www.agapelogos.pl>

## Polski

Autorski kod projektu oraz nowe skrypty i opracowania tego wydania są udostępniane na **GNU Affero General Public License, wersja 3 lub późniejsza (AGPL-3.0-or-later)**, z wyjątkami wskazanymi poniżej. Pełny tekst znajduje się w `LICENSE`; [wersja oficjalna GNU](https://www.gnu.org/licenses/agpl-3.0.html).

Atrybucja właściciela używa publicznej nazwy **Agape Logos** i adresu <https://www.agapelogos.pl>. Zachowano oznaczenia innych autorów i współtwórców. Licencje zewnętrznych bibliotek instalowanych jako zależności pozostają odrębne; dodanie AGPL do projektu nie zmienia ich warunków.

### Wcześniejsze uprawnienia

Zachowane pliki MIT dotyczą wcześniejszych komponentów projektu:

- `history/v001/LICENSE`
- `history/v0021/LICENSE`
- `source/v003/LICENSE`

AGPL jest dodatkowym licencjonowaniem autorskiego kodu w obecnym wydaniu. Nie cofa uprawnień nadanych wcześniej na MIT. Wpisy dotyczące licencji w archiwalnych plikach opisują także historię odpowiednich komponentów.

### Jeden zewnętrzny przykład Universal Dependencies

**Zakres:** `source/v003/src/rnql_dependency_induction/data/pdb_official_xcomp_pred_example.conllu` wraz z towarzyszącą notką `NOTICE_PDB_EXAMPLE.md`.

To skrócony, przepisany przykład CoNLL-U z [oficjalnej dokumentacji relacji `xcomp:pred`](https://universaldependencies.org/pl/dep/xcomp-pred.html), wykorzystany jako fixture zgodności parsera. Zgodnie z zachowaną notką źródłową i [licencją UD Polish PDB](https://universaldependencies.org/treebanks/pl_pdb/index.html) pozostaje na **CC BY-NC-SA 4.0**; [tekst licencji](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode).

Atrybucja: **Universal Dependencies contributors; UD Polish PDB**. Oficjalna strona wymienia Alinę Wróblewską, Daniela Zemana, Jana Maška i Rudolfa Rosę jako współtwórców udostępnienia tego treebanku w UD. Modyfikacja: przykład skrócono do pierwszej części zdania, zakończono kropką i zapisano jako fixture testowy.

Ograniczenia NC i SA dotyczą tego przykładu; AGPL kodu nie zastępuje jego licencji. Pliki `synthetic_train.conllu` i `synthetic_holdout.conllu` w tym samym katalogu są przykładami syntetycznymi projektu. Pełne korpusy UD Polish PDB/PUD ani pełny pochodny dump profili nie są dołączone; rejestry ich źródeł nie oznaczają redystrybucji samych korpusów.

## English

Original project code and new release scripts and written material are provided under the **GNU Affero General Public License, version 3 or any later version (AGPL-3.0-or-later)**, subject to the exceptions below. The full text is in `LICENSE`; see the [official GNU version](https://www.gnu.org/licenses/agpl-3.0.html).

The owner is publicly credited as **Agape Logos**, <https://www.agapelogos.pl>. Other authors' and contributors' notices are retained. External libraries installed as dependencies retain their own licenses; the project's AGPL grant does not change those terms.

The MIT files listed above preserve earlier grants for the respective legacy components. AGPL is an additional license for original code in this release; it does not withdraw permissions already granted under MIT. Historical license metadata also records the history of the relevant components.

### One external Universal Dependencies fixture

**Scope:** `source/v003/src/rnql_dependency_induction/data/pdb_official_xcomp_pred_example.conllu` and its `NOTICE_PDB_EXAMPLE.md`.

This shortened, transcribed CoNLL-U example comes from the [official `xcomp:pred` documentation](https://universaldependencies.org/pl/dep/xcomp-pred.html). In accordance with the retained source notice and the [UD Polish PDB license](https://universaldependencies.org/treebanks/pl_pdb/index.html), it remains under **CC BY-NC-SA 4.0**; [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode).

Attribution: **Universal Dependencies contributors; UD Polish PDB**. The official treebank page credits Alina Wróblewska, Daniel Zeman, Jan Mašek and Rudolf Rosa for contributing this treebank to UD. Modification: the example was shortened to its first clause, terminated with a full stop and saved as a parser fixture.

The fixture retains its noncommercial and ShareAlike conditions; the code's AGPL grant does not replace them. Adjacent `synthetic_train.conllu` and `synthetic_holdout.conllu` are original synthetic examples. Full UD Polish PDB/PUD corpora and the complete derived profile dump are not bundled. Source registry entries do not mean the underlying corpora are redistributed.
