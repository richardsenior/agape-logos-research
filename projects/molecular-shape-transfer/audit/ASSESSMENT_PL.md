# Ocena naukowa: K124.C9

## Zamrożony model

Kształt energii celu jest kopiowany ze znormalizowanej krzywej dimeru wodnego:

`E_cel(r/re) = E_cel(1) · E_woda(r/re) / E_woda(1)`.

Energia równowagi i skala odległości celu są podane. Model przewiduje pozostały kształt przy tych kotwicach; nie oblicza całej powierzchni energii od podstaw. Dane S66x8 to referencyjne obliczenia chemii kwantowej, nie bezpośrednie pomiary laboratoryjne.

## Uczciwy zakres sukcesu

W zestawie jest jedna kotwica wodna oraz 12 układów nowych/stress. Pięć wybranych układów z wiązaniem wodorowym daje średni względny MAE około 1,8929% i korelację około 0,99933. Średni względny MAE dla wszystkich 12 to około 14,22%. Wybrane układy dyspersyjne mają błędy ponad 50%, wskazując ograniczony zakres transferu kształtu.

Źródłowy `gate_result` jest wpisanym na stałe napisem PASS. Nasz runner nie traktuje go jako testu: oblicza rzeczywiste metryki, kontroluje liczności, identyczność kotwicy i obecność negatywnych przypadków. Cały mały model jest odtwarzany z JSON źródłowego i konfiguracji. Rdzeń pozostaje niezmieniony.

## Wartość i rozwój

To przejrzysta hipoteza transferu w określonej rodzinie oddziaływań i lekki benchmark. Sama normalizacja potencjału nie ustanawia nowości. Mocniejszy wynik wymaga pełnego S66x8, podziału leave-family-out, równych kotwic dla porównań oraz oceny pochodnych energii i sił. Nie wolno rozszerzać wyniku pięciu wybranych układów na wszystkie wiązania wodorowe.

Źródło, konfiguracja i referencje danych: `../source/c9/`. Bieżące metryki: `../verification/holdout/`, `../verification/latest.json`.
