# Jak czytać statusy naukowe

Każde twierdzenie w `PROJECT.json` ma jeden status:

| Status | Znaczenie |
| --- | --- |
| ZNANE | Wynik istniejący w literaturze; podaj źródło lub standardowy dowód |
| DEFINICJA | Reguła wybrana przy budowaniu modelu |
| WYNIK_NUMERYCZNY | Wynik konkretnego eksperymentu z zakresem danych i kontrolą |
| HIPOTEZA | Interpretacja lub twierdzenie czekające na rozstrzygnięcie |
| OBOWIĄZEK_DOWODOWY | Brakujący krok do deklarowanego twierdzenia |
| OBRAZ | Intuicja pomocna w odkrywaniu i formułowaniu modelu |
| TRANSFER | Przeniesienie konstrukcji do innej domeny, wymagające własnej walidacji |

Status pakietu `verification.status` opisuje wykonanie kontroli, nie status
wszystkich twierdzeń. `passed` może oznaczać, że poprawnie odtworzono również
kontrprzykład albo znany błąd. Szczegóły są w `verification.details` i raporcie.
`partial`, `source_review` i `not_run` muszą zachować swoje literalne znaczenie.

## Warunki naukowego awansu

Dobry efekt powinien przetrwać sprawdzenie implementacji, uczciwy baseline,
kontrolę wyboru modelu i — gdy to część twierdzenia — nowy zakres danych.
Formalny dowód wymaga wszystkich założeń i kroków. Skończona siatka obliczeń
nie dowodzi twierdzenia dla dowolnego rozmiaru.

Przykłady granic zachowanych w tej kolekcji:

- Selekcja po skasowaniu `00` zwiększa udział `11` także po przestawieniu kodu.
- Wspólny schemat adapterów RIL nie ustanawia wspólnego prawa fizycznego.
- Kodowanie cech pierwszymi nie wyprowadza semantyki z wartości tych pierwszych.
- Nowy symbol znaleziony przez ograniczoną syntezę jest nowy względem biblioteki
  i budżetu; nie stanowi dowodu absolutnej niewyrażalności.
- Zgodne lokalne opisy mogą wymagać dodatkowej informacji o sklejeniu,
  orientacji, korelacjach i niewidocznych kierunkach.
- Mały błąd rekonstrukcji nie jest automatycznie dobrą predykcją, jeśli
  rekonstrukcja zachowuje residual albo korzysta z lokalnych odczytów testowych.

Wynik negatywny jest wartościowy, kiedy pozwala rozstrzygnąć konkretną hipotezę
lub ujawnia założenie, które trzeba jawnie dopisać do modelu.
