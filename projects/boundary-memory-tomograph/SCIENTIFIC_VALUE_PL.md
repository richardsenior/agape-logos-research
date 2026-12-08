# Tomograf pamięci — odkrywanie ukrytej struktury

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Interwencyjne grupowanie jest obiecujące; globalny klasyfikator ma odtworzony błąd niezmienniczości. Priorytetem jest naprawa kryterium, zanim rozszerzy się zakres deklaracji.

## Wartość naukowa

Wartościowy jest protokół aktywnego poznawania układu oraz wyraźne oddzielenie obserwacji od interwencji. Lokalna rekonstrukcja par i makrogrup zachowuje poprawność po zmianie oznaczeń, co daje konkretny rdzeń do dalszego rozwoju. Najsilniejsze pierwotne twierdzenie o klasyfikacji globalnej nie przechodzi prostej kontroli niezmienniczości. Publikacyjnie projekt należy przedstawiać jako laboratorium identyfikowalności z zachowanym kontrprzykładem; pozytywny wynik lokalny i negatywny globalny mają różny status.

## Podstawa oceny

Świeżo powtórzony oryginalny przypadek: klasy 31/31, pary 27/27, makrogrupy 27/27. Po permutacji portów [3,0,6,1,7,4,2,5], z poprawnie przepisanymi odpowiedziami i prawdą, klasy 10/31; pary i grupy nadal 27/27. Przypadek permutacji nie zawiera szumu, więc spadku nie wyjaśnia zaszumienie pomiaru.

## Ograniczenia

Generator narzuca rodzinę 8→4→2. Globalny odczyt zależy od konwencji znaków i orientacji; błąd nie został naprawiony. Wyniki szumowe 29/31 przy 1% oraz 11/31 przy 2% są archiwalne. Katalog private zawiera syntetyczną prawdę eksperymentu, nie prywatne pomiary użytkownika.

## Następny test

Zastąpić zależny od znaków opis globalny niezmienniczymi podprzestrzeniami albo orientacją ustaloną z danych. Po zamrożeniu rozwiązania sprawdzić losowe permutacje, nową rodzinę generatorów i silną aktywną metodę porównawczą, osobno raportując pary i klasy.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — Powtórzenie oryginalnego przypadku oraz kontrprzykładu z bezszumową permutacją portów. Sukces runnera oznacza reprodukcję także porażki modelu.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Szersze próby z nowymi ziarnami, bezszumowy oryginał i kampania 1%/2% szumu pozostają wynikami historycznymi; nie zostały ponowione w tej ocenie.

## Materiały źródłowe

- [projects/boundary-memory-tomograph/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/boundary-memory-tomograph/audit/reproduce_port_permutation.py](audit/reproduce_port_permutation.py)
- [projects/boundary-memory-tomograph/verification/tomograph/audit_results.json](verification/tomograph/audit_results.json)
- [projects/boundary-memory-tomograph/audit/HISTORICAL_AUDIT_PL.md](audit/HISTORICAL_AUDIT_PL.md)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
