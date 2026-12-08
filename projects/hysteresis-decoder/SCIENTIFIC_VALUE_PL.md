# Hysteretic Law Decoder — przewidywanie układów z pamięcią

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Najbardziej bezpośrednia droga do sprawdzalnej korzyści inżynierskiej: jawny stan, ablacją kontrolowany model i utrzymana przewaga po naprawie słabego porównania.

## Wartość naukowa

To wartościowy prototyp identyfikacji i prognozowania układów z pamięcią. Najmocniejszym wynikiem jest utrzymanie przewagi całego modelu po skorygowaniu istotnego błędu metody odniesienia, a także możliwość interwencyjnego wyłączania mechanizmów. Obecne dowody uzasadniają dalsze badania zastosowania reprezentacji historii; nie wykazują uniwersalnego prawa materiałowego ani wyjątkowości komponentu nazywanego DNA. Szansa na pracę badawczą jest realna pod warunkiem wykonania niezależnego pomiarowego testu i porównania z mocnymi metodami przy równym budżecie.

## Podstawa oceny

Ponownie nauczono pięć modeli i odtworzono 60 prognoz, z zerową różnicą względem zapisanych predykcji. Mediana NRMSE: pełny model 0,05031; wariant bez historii po korekcie wyrazu wolnego 0,08164; pierwotny błędny wariant 0,95631. Pełny model wygrywa 52/60. Historyczna ablacja DNA ma medianę około 0,05049, czyli jego własny wkład to około 0,35% poprawy względnej mediany.

## Ograniczenia

Pięć syntetycznych światów ma osobne treningi; to nie transfer bez uczenia do nieznanego układu. Przyszłe wymuszenie jest znane. Duża część pierwotnie raportowanej przewagi wynikała z pominiętego wyrazu wolnego w baseline. Wynik pełnego modelu nie może być przypisany automatycznie pojedynczemu składnikowi DNA.

## Następny test

Zamrozić reprezentację i kryterium sukcesu, wybrać nowy obiekt pomiarowy oraz wymuszenie niedostępne podczas strojenia, a następnie porównać długą symulację z modelami pamięci o takim samym budżecie danych, parametrów i warunków początkowych.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — Ponowne uczenie na pięciu syntetycznych zbiorach oraz wszystkie 60 prognoz i korekta wyrazu wolnego uczona wyłącznie na treningu; pełny model niezmieniony.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Szczegółowe ablacją rozdzielone wyniki DNA oraz inne historyczne kampanie pozostają w źródłach. Obecne uruchomienie nie dodaje nowej domeny ani pomiarów.

## Materiały źródłowe

- [projects/hysteresis-decoder/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/hysteresis-decoder/audit/reproduce_intercept_control.py](audit/reproduce_intercept_control.py)
- [projects/hysteresis-decoder/verification/audit_direct_intercept.json](verification/audit_direct_intercept.json)
- [projects/hysteresis-decoder/source/v09b/src/continuous_dna_model.py](source/v09b/src/continuous_dna_model.py)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
