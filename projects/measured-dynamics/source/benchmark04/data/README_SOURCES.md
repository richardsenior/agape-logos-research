# Źródła danych MRK v0.4

## Silverbox

- Oficjalna strona benchmarku: `https://www.nonlinearbenchmark.org/benchmarks/silverbox`
- Archiwum: `SilverboxFiles.zip`
- SHA-256: `2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c`
- Plik użyty: `SilverboxFiles/SNLS80mV.mat`
- Loader referencyjny: pakiet `nonlinear_benchmarks`, moduł Silverbox.

## Cascaded Tanks

- Oficjalna strona benchmarku: `https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks`
- Archiwum: `CascadedTanksFiles.zip`
- SHA-256: `eb0fa05851e8a7136846c2e3b61fbef87def78d0852c86ab91b02ac5db541b51`
- Plik użyty: `CascadedTanksFiles/dataBenchmark.mat`
- Zmienne: `uEst`, `yEst`, `uVal`, `yVal`, `Ts`.

## Bouc–Wen

Kod `src/bouc_wen_control.py` generuje lokalną kontrolę dodatnią zgodnie z kanoniczną rodziną równań Bouc–Wena. Nie używa oficjalnego testu MATLAB i nie powinien być przedstawiany jako publiczny pomiar.

## Uwaga licencyjna

Pakiet zachowuje oryginalne archiwa bez modyfikacji wraz z zawartymi w nich dokumentami źródłowymi. Przy publicznym rozpowszechnianiu należy zachować cytowania i warunki licencji wskazane przez autorów benchmarków.
