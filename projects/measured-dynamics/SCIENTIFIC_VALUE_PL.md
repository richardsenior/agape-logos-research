# Dynamika na pomiarach — sprawdzian modeli poza symulacją

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Najważniejszy pomost do danych rzeczywistych i uczciwej oceny modeli. Priorytet dotyczy rozwoju procedury eksperymentalnej, nie nowości samego NARX ani udowodnionej przewagi na wszystkich zbiorach.

## Wartość naukowa

Największą wartością jest konfrontacja pomysłów z publicznymi pomiarami i zachowanie zarówno sukcesu, jak i nieudanego transferu. Projekt daje użyteczny warsztat porównywania reprezentacji, swobodnej symulacji oraz konserwatywnego zwiększania wymiaru. Przynajmniej część skutecznego modelu jest standardowym wielomianowym NARX; obecna dokumentacja nie uzasadnia twierdzenia o nowym prawie fizycznym ani przewadze nad najlepszymi metodami identyfikacji. Jako podstawa zamrożonego, niezależnego benchmarku ma wysoką wartość rozwojową.

## Podstawa oceny

Świeżo odtworzono 15 trajektorii zamrożonych modeli i potwierdzono brak użycia niedostępnego ogona odpowiedzi. Silverbox: RMSE około 0,379 mV na multisine i 0,654 mV na pełnym arrowhead. Cascaded Tanks: pełny wariant około 0,759 V, ablacja 0,621 V. Ponowione certyfikaty FLOOR0.8A przeszły kontrole liftu, ilorazu względem widocznej przestrzeni i przyrostu rangi.

## Ograniczenia

Nie powtórzono wyboru ani uczenia modeli MEASURED0.4. Część runnerów FLOOR0.8A odczytuje historyczne wyniki discovery; ich start nie jest niezależnym odkryciem. Negatywny rezultat zbiorników ogranicza ogólność metody. Różnych jednostek i skal błędu zbiorów nie należy bezpośrednio porównywać. Publiczna paczka wymaga osobnego pobrania oryginalnego zbioru Silverbox i uruchomienia dołączonego importera; brak tych danych w dystrybucji nie jest negatywnym wynikiem metody. Świeże kontrole wykonano na dostarczonym archiwum zawierającym dane.

## Następny test

Zaprojektować przed analizą nowy protokół pomiarowy, zamrozić mocne metody odniesienia i rozliczać długą swobodną symulację, odporność na zmianę wymuszenia oraz koszt modelu. Pełny proces selekcji i dopasowania wykonać bez dostępu do końcowego testu.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — Replay 15 zapisanych modeli, interwencja w niedostępny ogon odpowiedzi oraz formalne certyfikaty FLOOR0.8A; bez ponownego dopasowania i pełnego discovery. Wykonano na pełnym oryginalnym archiwum, przed wydzieleniem Silverbox z publicznej dystrybucji.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wybór modeli MEASURED0.4 i pełne wyniki discovery FLOOR0.8A pozostają archiwalne. Konserwatywna odmowa nowej osi w surowych pomiarach to wynik zachowanej kampanii.

## Materiały źródłowe

- [projects/measured-dynamics/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/measured-dynamics/run_checks.py](run_checks.py)
- [projects/measured-dynamics/verification/measured_frozen_replay.json](verification/measured_frozen_replay.json)
- [projects/measured-dynamics/source/benchmark04/src/mrk_v04.py](source/benchmark04/src/mrk_v04.py)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
