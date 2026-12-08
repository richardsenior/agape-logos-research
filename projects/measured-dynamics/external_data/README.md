# Silverbox: lokalny import danych / local data import

Agape Logos: <https://www.agapelogos.pl>

## Polski

### Źródło i zakres dystrybucji

Oficjalna strona zbioru: <https://www.nonlinearbenchmark.org/benchmarks/silverbox>.
Pobierz z niej oryginalny plik **SilverboxFiles.zip** i zachowaj informacje
o autorach oraz zalecane cytowanie podane przez dystrybutora. Nie pobieraj
niezweryfikowanej kopii o podobnej nazwie.

W przeglądzie wydawniczym z 8 grudnia 2026 r. nie ustalono jednoznacznego
uprawnienia do dalszego rozpowszechniania pomiarów Silverbox na podstawie
sprawdzonych stron i pliku README archiwum. Dlatego ta publiczna paczka
udostępnia kod, modele, wyniki zbiorcze oraz własne historyczne prognozy,
a oryginalne pomiary użytkownik importuje lokalnie. To ograniczenie zakresu
dystrybucji, nie negatywny wynik naukowy. Licencja AGPL kodu nie nadaje praw
do danych osób trzecich. Przy korzystaniu ze zbioru należy sprawdzić jego
aktualne warunki na stronie źródłowej.

Oczekiwany oryginalny ZIP ma **5 793 999 bajtów** i SHA-256:

```text
2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c
```

Importer nie łączy się z siecią. Przy innym skrócie kończy działanie przed
instalacją plików. Nie należy zmieniać oczekiwanego skrótu tylko po to,
aby zaakceptować inną wersję zbioru; byłby to nowy eksperyment wymagający
osobnego przeglądu protokołu i referencji.

### Uruchomienie

Z katalogu projektu `measured-dynamics`, po aktywowaniu środowiska Python:

```bash
python -m pip install -r requirements.txt
python prepare_external_data.py --silverbox-archive /lokalna/sciezka/SilverboxFiles.zip
python run_checks.py
```

Ścieżkę zawierającą spacje otocz cudzysłowem. Archiwum pozostaje na Twoim
komputerze; importer nie wysyła go do żadnej usługi.

Importer odtwarza 17 plików: dwie kopie oryginalnego ZIP, sześć podziałów
FLOOR0.8A i dziewięć plików potrzebnych do odtworzenia prognoz MEASURED0.4.
Wykorzystuje niezmieniony `PREPARE_DATA.py` oraz oryginalny loader Silverbox.
Nie uczy modeli, nie uruchamia wyboru modelu i nie oblicza prognoz na nowo.
Najpierw przygotowuje pliki w katalogu tymczasowym i sprawdza typ, kształt
oraz skrót każdej odtworzonej tablicy, a dopiero potem instaluje zadeklarowane
pliki lokalne. Pozostałe źródła, modele i dane Cascaded Tanks pozostają
niezmienione.

### Niezależny punkt odniesienia

`silverbox_prediction_reference.npz` zawiera wyłącznie dziewięć historycznych
ogonów `y_pred` po pierwszych 50 próbkach inicjalizacji. Nie zawiera `u`,
`y_true` ani początkowych pomiarów. Wartości pochodzą z wcześniejszego
obliczenia projektu i nie są tworzone przez importer. Dzięki temu późniejsza
symulacja jest porównywana z zachowanym wynikiem, a nie z kopią własnego
nowego wyniku.

Podczas lokalnego importu `u` i `y_true` pochodzą z oryginalnego zbioru.
Pierwsze 50 wartości `y_pred` rekonstruuje się z dozwolonej inicjalizacji,
wykonując pierwotną normalizację i denormalizację. Zachowane ogony są następnie
dołączane bez ponownego prognozowania. Porównanie z historią w `run_checks.py`
obejmuje próbki **po inicjalizacji**. Manifest zawiera skróty oryginalnych
plików i wszystkich ich tablic; format kompresji ZIP/NPZ nie jest dowodem
tożsamości numerycznej, dlatego tablice są sprawdzane oddzielnie.

Bez lokalnych danych `run_checks.py` zapisuje status `blocked_external_data`
i zwraca kod 2. Nie raportuje `passed` i nie uruchamia wtedy oceny naukowej.
Poprawny import zapisuje osobny status `imported_and_verified`; dopiero
uruchomienie `run_checks.py` wykonuje właściwe sprawdzenia reprodukcji.

Lista wyłączonych plików znajduje się w `silverbox_manifest.json` oraz
w projektowym `.gitignore`. Po lokalnym imporcie nie dodawaj tych pomiarów
do publicznego repozytorium ani nowego archiwum ZIP. Sam `.gitignore`
nie filtruje plików pakowanych narzędziem innym niż Git.

## English

### Source and distribution scope

Official dataset page: <https://www.nonlinearbenchmark.org/benchmarks/silverbox>.
Obtain the original **SilverboxFiles.zip** from that page and retain the
dataset authorship and citation information supplied by its distributor.

The publication review dated 8 December 2026 did not establish explicit
redistribution permission from the inspected pages and archive README.
The public package therefore includes code, frozen models, aggregate metrics
and historical model predictions; users import the original measurements
locally. This distribution decision is not a negative scientific result.
The code's AGPL license does not relicense third-party measurements. Check
the source website for the current terms applicable to your use.

The pinned archive contains **5,793,999 bytes** and has SHA-256:

```text
2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c
```

The importer makes no network requests. A different digest stops the import
before any files are installed. Accepting a different dataset version would
require a separate review of the experimental protocol and references.

### Running the experiment

From the `measured-dynamics` project directory, with a Python environment active:

```bash
python -m pip install -r requirements.txt
python prepare_external_data.py --silverbox-archive /local/path/SilverboxFiles.zip
python run_checks.py
```

Quote paths containing spaces. The archive is processed locally and is not
uploaded to any service.

The importer restores 17 files: two original archive copies, six FLOOR0.8A
split files and nine MEASURED0.4 prediction packages. It runs the unchanged
`PREPARE_DATA.py` and original Silverbox loader. It performs no training,
model selection or forecast simulation. Files are staged in a temporary
directory; array names, shapes, types and digests are verified before the
declared local files are installed. Other source files, models and Cascaded
Tanks data are not changed.

### Independent historical reference

`silverbox_prediction_reference.npz` contains only nine historical `y_pred`
tails after the first 50 initialization samples. It contains no measured
`u`, `y_true` or initialization observations. These predictions were retained
from an earlier project run and are never regenerated by the importer.

Measured inputs and targets are reconstructed from the user-supplied original
archive. The first 50 `y_pred` values are reconstructed from the permitted
initialization using the original normalization and inverse normalization.
The historical tails are then attached unchanged. The replay compares
**post-initialization** predictions against those independent saved outputs.
It therefore does not compare a newly simulated output with a duplicate of
itself. The manifest records original file digests and per-array signatures;
numeric identity is checked separately from ZIP/NPZ container bytes.

When local data are missing, `run_checks.py` records `blocked_external_data`,
exits with code 2 and does not run the scientific replay. A successful import
records `imported_and_verified`; it is not itself a successful scientific
evaluation. Run `python run_checks.py` afterwards.

The 17 excluded measurement files are listed in `silverbox_manifest.json`
and the project's `.gitignore`. Keep them out of public commits and ZIP
exports after importing locally. `.gitignore` does not automatically filter
archives created by tools outside Git.
