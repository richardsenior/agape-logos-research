# Ocena naukowa: narodziny niezależnej fazy

## Operacyjny sens modelu

Atlas próbuje rozróżnić nowy niezależny stopień fazowy od harmonicznej istniejącej fazy. Decyzja korzysta z residualu, transportu pomiędzy lokalnymi opisami, sprawdzianu poza próbką i kraty harmonicznej. To użyteczny problem identyfikacji reprezentacji: liczba obserwowanych harmonicznych nie jest automatycznie liczbą niezależnych faz.

Pakiet zachowuje jawne kontrole: harmonia jednej fazy, quasiokresowość, niezależne kanały, modulacja amplitudy, chirp, szum i świat płaski. Model umie też zwrócić stan nierozstrzygnięty. Cztery niezależne fazy zmieszane w jednym kanale pozostają granicą aktualnej metody.

## Bieżąca weryfikacja

Runner ponownie wykonuje 15 testów jednostkowych, niezależny audyt matematyczny i dwa kluczowe światy. Dla wspólnych harmonicznych otrzymuje wymiar 1 i brak nowego narodzenia, a dla pary quasiokresowej wymiar 2 i jeden nowy kordon. Wyniki są obliczane ponownie, nie tylko odczytywane z zamrożonych raportów. Inne raporty kampanii pozostają zachowane jako historyczne artefakty.

Oryginalny `RUN_ALL.py` zawiera weryfikację manifestu całej historycznej paczki. Obecny snapshot usuwa zbędne kopie i konwersacyjne materiały, więc właściwy dla tego wydania jest `run_checks.py` oraz `PROVENANCE.json`. Nie podmieniono starych hashy. Pełne światy można odtwarzać narzędziem `synthetic_experiments.py` w katalogu źródłowym.

## Ocena

To obiecujący prototyp narzędzia do wyboru wymiaru, o umiarkowanej sile empirycznej. Nie ustalono przewagi nad Fourierem, SSA ani metodami Koopmana i nie wykonano testu na niezależnym sygnale rzeczywistym. Nowe porównanie powinno szczególnie uwzględnić bliskie częstości, długość okna, niestacjonarność i szum. Nazwa „narodziny wymiaru” odnosi się tutaj do decyzji modelu, nie fizycznego tworzenia wymiarów przestrzeni.

Źródła: `../source/v045/`. Nowe raporty: `../verification/latest.json`.
