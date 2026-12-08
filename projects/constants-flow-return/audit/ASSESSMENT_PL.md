# Ocena naukowa: stałe, pamięć i kolejność

## Zakres i genealogia

Pakiet obejmuje POINTED25B, RAW_CARRY25C, COUPLED_RETURN25D, FINITE_RESOLUTION25F oraz oddzielną gałąź Genesis26A. 25E występuje w opisach genealogii, ale nie dołączamy go jako samodzielnego uruchamialnego snapshotu. Nazw wersji nie należy traktować jako dowodu jednej ciągłej linii rozwoju.

W 25B trzy konstrukcje są czytelne: złożenia małych przyrostów dają granicę e; dwuwymiarowa algebra J²=−I i aktualizacja Cayleya dają sinus/cosinus oraz czas zamknięcia; minimalny operator pamięci dwuslotowej wybiera macierz Fibonacciego i jej promień Perrona phi. Stałe nie są wpisane cyframi do tych generatorów. Wynik jest zgodny ze znaną matematyką przy zadanej klasie operatorów i normalizacji.

## Najważniejsza kontrola przyczynowa

Zastąpienie odczytu skalarnego FLOW przez stałe 1 nie zmienia w `resolution_row` wyniku RETURN ani LIFT. RETURN bramkuje liczbę kroków LIFT, ale sama architektura operatora została wybrana wcześniej. Zmiana szybkości zegara zmienia czas powrotu; pomnożony przez szybkość odzyskuje on tę samą normalizację pi. Wspólne wystąpienie stałych nie dowodzi więc, że jedna dowolna pamięć wybiera je bez dodatkowych warunków.

25C/D/F warto zachować jako rozwój pojęć rangi predykcyjnej, obserwowalnego przeniesienia, pamięci zachowanej i aktywnej oraz progów seal/reopen. Oryginalny kod każdej wersji jest osobno. Koszt i klasa dopuszczalnych praw nadal wymagają uzasadnienia i kontroli ablacyjnych.

## Bieżące sprawdzenia

Runner ponawia kontrolę odłączenia FLOW, 257 punktów trygonometrycznych na czterech rozdzielczościach, zmianę zegara, enumerację macierzy 2×2 z wpisami 0–8 i kontrole algebraiczne Genesis26A. Najdrobniejszy krok daje błąd składowych trygonometrycznych poniżej 10^−7. Kontrole pokazują też, że przemienny pierścień zespolony nie jest sam w sobie nieprzemienną pamięcią kolejności. Nie uruchamiamy ponownie wszystkich gate 25C/D/F w domyślnym sprawdzeniu.

## Granica twierdzenia

Zbieżność algorytmów jest wynikiem; pierwotna geneza e, pi, phi z samego porządku jest hipotezą. Wartościowy kolejny eksperyment powinien zamrozić jeden mechanizm, pozwolić treści residualu zmieniać przyszły przepływ i wykazać odporność na dozwolone zmiany zegara, metryki oraz alfabetu.

Szczegółowy wcześniejszy audyt: `POINTED_AUDIT_PL.md`. Bieżące wyniki: `../verification/latest.json`. Pochodzenie: `../PROVENANCE.json`.
