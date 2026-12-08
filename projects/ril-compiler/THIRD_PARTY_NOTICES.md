# Licencje i materiały zewnętrzne / Licensing and third-party notices

**Projekt / Project:** `ril-compiler`  
**Wydanie / Release:** 2026-12-08  
**Agape Logos:** <https://www.agapelogos.pl>

## Polski

Autorski kod projektu oraz nowe skrypty i opracowania tego wydania są udostępniane na **GNU Affero General Public License, wersja 3 lub późniejsza (AGPL-3.0-or-later)**, z wyjątkami wskazanymi poniżej. Pełny tekst znajduje się w `LICENSE`; [wersja oficjalna GNU](https://www.gnu.org/licenses/agpl-3.0.html).

Atrybucja właściciela używa publicznej nazwy **Agape Logos** i adresu <https://www.agapelogos.pl>. Zachowano oznaczenia innych autorów i współtwórców. Licencje zewnętrznych bibliotek instalowanych jako zależności pozostają odrębne; dodanie AGPL do projektu nie zmienia ich warunków.

### Wcześniejsze uprawnienia

Zachowane pliki MIT dotyczą wcześniejszych komponentów projektu:

- `history/v024a/LICENSE_CODE_MIT.txt`
- `source/v024b/LICENSE_CODE_MIT.txt`

AGPL jest dodatkowym licencjonowaniem autorskiego kodu w obecnym wydaniu. Nie cofa uprawnień nadanych wcześniej na MIT. Wpisy dotyczące licencji w archiwalnych plikach opisują także historię odpowiednich komponentów.

### Dokumentacja poprzednich wersji

**Zakres:** dokumentacja w `history/v024a/` i `source/v024b/`, objęta zachowanymi plikami `LICENSE_DOCUMENTATION_CC_BY_SA_4.0.txt`. Jej dotychczasowe warunki **CC BY-SA 4.0** pozostają w mocy; [tekst licencji](https://creativecommons.org/licenses/by-sa/4.0/legalcode).

### EEG Eye State

**Zakres:** `source/v024b/data/EEG_Eye_State.arff`.

**Oliver Roesler (2013), EEG Eye State [Dataset], UCI Machine Learning Repository**, DOI [10.24432/C57G7J](https://doi.org/10.24432/C57G7J). [Oficjalny rekord](https://archive.ics.uci.edu/dataset/264/eeg+eye+state) podaje **CC BY 4.0**; [tekst licencji](https://creativecommons.org/licenses/by/4.0/legalcode). Plik pomiarowy zachowano jako odziedziczone wejście bez modyfikacji. Nie jest to prywatny pomiar autora projektu.

### Struktury PDB/mmCIF

**Zakres:** `source/v024b/data/protein_structures/` oraz `source/v024b/data/external_holdout/4HHB.cif`. Identyfikatory: **1CRN, 1ENH, 1FCB, 1GHS, 1L2Y, 1ONR, 1PKL, 1PYM, 1UBQ, 1VII, 2CI2, 4HHB**.

Zgodnie z [zasadami wwPDB](https://www.wwpdb.org/about/usage-policies) dane archiwum PDB są udostępnione jako **CC0 1.0**; [tekst narzędzia prawnego](https://creativecommons.org/publicdomain/zero/1.0/legalcode). Zachowano nazwiska autorów struktur i cytowania wewnątrz plików. Rekordy źródłowe są dostępne przez `https://www.rcsb.org/structure/ID`, gdzie `ID` to powyższy identyfikator. `source/v024b/data/protein_backbone_torsions.csv` zawiera projektowe obliczenia wykonane na tych strukturach.

### Model wody

`source/v024b/data/water_rotor_state.csv` pochodzi z projektowego `COHERENCE_ROTOR_v1`. To wynik modelu syntetycznego, a nie zewnętrzny pomiar wody. Nie wprowadzono dla niego cudzej licencji zbioru pomiarowego.

## English

Original project code and new release scripts and written material are provided under the **GNU Affero General Public License, version 3 or any later version (AGPL-3.0-or-later)**, subject to the exceptions below. The full text is in `LICENSE`; see the [official GNU version](https://www.gnu.org/licenses/agpl-3.0.html).

The owner is publicly credited as **Agape Logos**, <https://www.agapelogos.pl>. Other authors' and contributors' notices are retained. External libraries installed as dependencies retain their own licenses; the project's AGPL grant does not change those terms.

The MIT files listed above preserve earlier grants for the respective legacy components. AGPL is an additional license for original code in this release; it does not withdraw permissions already granted under MIT. Historical license metadata also records the history of the relevant components.

### Documentation from earlier versions

**Scope:** documentation in `history/v024a/` and `source/v024b/`, covered by the retained `LICENSE_DOCUMENTATION_CC_BY_SA_4.0.txt` files. Its existing **CC BY-SA 4.0** terms remain in effect; [legal code](https://creativecommons.org/licenses/by-sa/4.0/legalcode).

### EEG Eye State

**Scope:** `source/v024b/data/EEG_Eye_State.arff`.

**Oliver Roesler (2013), EEG Eye State [Dataset], UCI Machine Learning Repository**, DOI [10.24432/C57G7J](https://doi.org/10.24432/C57G7J). The [official record](https://archive.ics.uci.edu/dataset/264/eeg+eye+state) specifies **CC BY 4.0**; [legal code](https://creativecommons.org/licenses/by/4.0/legalcode). The inherited measurement file is retained unmodified. It is not a private EEG recording of the project owner.

### PDB/mmCIF structures

**Scope:** `source/v024b/data/protein_structures/` and `source/v024b/data/external_holdout/4HHB.cif`. The 12 structure identifiers are listed in the Polish section above.

The [wwPDB usage policy](https://www.wwpdb.org/about/usage-policies) places PDB archive data under **CC0 1.0**; [legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode). Structure authors and scientific citations remain inside the files. Each record is available at `https://www.rcsb.org/structure/ID`, substituting its identifier. `source/v024b/data/protein_backbone_torsions.csv` contains project calculations derived from these structures.

### Water model

`source/v024b/data/water_rotor_state.csv` comes from the project's `COHERENCE_ROTOR_v1`. It is synthetic model output, not external water measurements. No third-party measurement-dataset license is assigned to it.
