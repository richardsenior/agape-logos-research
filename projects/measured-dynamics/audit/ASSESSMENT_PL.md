# Ocena naukowa: modele na pomiarach

## Dwa uzupełniające się eksperymenty

MEASURED0.4 porównuje wybrane reprezentacje dynamiki na publicznych pomiarach Silverbox i Cascaded Tanks. Bouc–Wen pełni rolę syntetycznej kontroli. FLOOR0.8A bada, czy residual uzasadnia dodatkową aktywną oś; może odmówić jej utworzenia. Zachowanie negatywnych wyników jest częścią wartości tego zestawu.

Źródłowy model Silverbox osiąga około 0,379 mV RMSE dla multisine, około 0,654 mV dla pełnego arrowhead i 0,387 mV w jego zdefiniowanym podzbiorze. Wybranym modelem jest wielomianowy NARX z 12 opóźnieniami, a nie wyprowadzone nowe prawo. Cascaded Tanks daje około 0,759 V wobec 0,621 V ablacji: tej części nie można przedstawiać jako sukcesu transferu. Wartości są w jednostkach odpowiednich danych i nie powinny być bezpośrednio porównywane między zbiorami.

W FLOOR0.8A zapisany wynik to konserwatywna odmowa narodzin nowej osi w surowych pomiarach. Kontrole z wstrzykniętym sygnałem rangi 1 i 2 sprawdzają, czy procedura potrafi wykrywać celowo dodany wymiar. Część źródłowych runnerów korzysta z gotowych wyników discovery, więc samo ich uruchomienie nie oznacza niezależnego ponownego odkrycia.

## Co wykonuje run_checks

Ponownie symuluje 15 zapisanych modeli bez ponownego wyboru i uczenia. Dodatkowo zmienia niedostępny ogon odpowiedzi docelowej na ogromne wartości i sprawdza, że predykcja pozostaje identyczna. To kontrola przyczynowości symulacji przy zadanym wymuszeniu. Uruchamia także świeże formalne certyfikaty 0.8A: ekwiwariancję liftu, iloraz względem widocznej przestrzeni na pomiarach i test przyrostu rangi. Nie powtarza całej kampanii discovery.

## Dane, reprodukcja i dalszy etap

Dołączone ZIP w `data/raw` są wejściami benchmarków, nie zbędnymi kopiami projektu. Zachowano historyczne deklaracje źródeł i praw do danych. Trzeba respektować ich warunki osobno od kodu. Następny krok to zamrożone, mocne baseline dla długiej symulacji oraz niezależny obiekt pomiarowy.

Szczegółowe metryki bieżącego replay: `../verification/measured_frozen_replay.json`; źródłowe protokoły: `../source/benchmark04/` i `../source/floor08a/`.
