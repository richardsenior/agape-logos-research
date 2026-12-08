# Ocena naukowa: aproksymacja z histerezą

## Dlaczego projekt pozostaje w selekcji

Model prognozuje odpowiedź układów z pamięcią na znane przyszłe wymuszenie, rozdzielając dyskretną trasę, ciągły stan oraz wagi. Reprezentacja ma znaczenie operacyjne: można usunąć historię, pomieszać strukturę albo wyłączyć poszczególne kanały i porównać wynik. To prototyp identyfikacji dynamiki, nie uniwersalne prawo materiałowe.

W archiwum jest pięć syntetycznych światów. Każdy ma własną część treningową około 58% trajektorii i 12 żądań prognozy. Słowo „unseen” w starszych opisach nie oznacza transferu bez uczenia do nowego świata. Aktualny runner ponownie uczy pięć modeli, tworzy wszystkie 60 prognoz i porównuje je z zapisanymi wynikami.

## Korekta porównania

Źródłowy wariant `no_history` pomija wyraz wolny. Przy wycentrowanych cechach wejściowych można jawnie dodać średni wektor współczynników z treningu, zachowując pozostałe wagi. Ta kontrola korzysta wyłącznie z treningu. Nie jest zmianą źródłowego pełnego modelu.

Mediana NRMSE pełnego modelu wynosi około 0,05031. Historyczny baseline bez historii daje około 0,95631, a po korekcie wyrazu wolnego około 0,08164. Pełny model nadal wygrywa w 52 z 60 przypadków, lecz rozmiar przewagi jest znacznie mniejszy niż sugerował niepoprawny baseline. Sama ablacja DNA daje medianę około 0,05049: ten składnik wnosi w tej kampanii około 0,35% poprawy względnej.

## Co uzasadniają wyniki

Wartość dotyczy procedury i spójnej prognozy z pamięcią. Brakuje sprawdzianu na nowym obiekcie pomiarowym i porównania przy tym samym budżecie danych, hiperparametrów i stanu początkowego. Należy zamrozić test przed zmianą reprezentacji oraz oddzielić prognozę przy znanym wymuszeniu od autonomicznego przewidywania wymuszenia.

Kod kontroli: `reproduce_intercept_control.py`. Liczbowe wyniki nowego uruchomienia i zakres: `../verification/audit_direct_intercept.json`, `../verification/latest.json`. Surowe dane, konfiguracja oraz historyczne wyniki są w `../source/v09b/`.
