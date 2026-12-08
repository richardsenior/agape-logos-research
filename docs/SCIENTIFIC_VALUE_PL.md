# Agape Logos - ponowna ocena wartości naukowej

**Wydanie: 2026-12-08**  
**Agape Logos · https://www.agapelogos.pl**

## Wniosek

Kolekcja zawiera wartościowy materiał do rozwijania metod obliczeniowych: małe
modele z pełną kontrolą przypadków, jawne eksperymenty z pamięcią, odtwarzalne
porównania oraz kontrprzykłady. Najwyższy priorytet dalszych prac mają Genesis,
Hysteretic Law Decoder, Dimension Birth Atlas i walidacja dynamiki na pomiarach.
Ich przewaga w tej selekcji wynika z jasno postawionego problemu, możliwości
odtworzenia oraz konkretnego następnego eksperymentu.

Obecna paczka nie ustala nowości naukowej wszystkich metod względem literatury
ani nie dowodzi jednej wspólnej teorii fizycznej. Wartość demonstratora,
narzędzia lub wyniku negatywnego może być wysoka bez takiej deklaracji.
Ocena jest analizą dostarczonych artefaktów i ponownych kontroli, a nie
recenzją czasopisma ani pełnym przeglądem pierwszeństwa w literaturze.

## Zakres i kryteria

Sprawdzono wszystkie 16 projektów z dostarczonego archiwum. Ponownie wykonano
ich wskazane kontrole; przy każdym rozdzielono bieżący bieg od zachowanych
wyników historycznych. Użyto tych samych modeli i danych. To sprawdzenie
odtwarzalności, a nie niezależna replikacja na nowych zbiorach. Kod źródłowy
modeli pozostał niezmieniony; aktualizacja wydania dotyczy opisów, licencji,+atrybucji, narzędzi kolekcji i lokalnego importu danych Silverbox.

Oceniano: ścisłość pytania i definicji, kompletność dowodów lub kontroli,
wykluczenie prostszych wyjaśnień, identyfikowalność mechanizmu, generalizację,
znaczenie wyniku ujemnego oraz możliwy wkład ponad znany punkt odniesienia.
Nie przyznawano punktów za samą skalę interpretacji ani podobieństwo metafor.

Priorytety oznaczają decyzję o dalszym rozwoju:

- **A:** główny kandydat do następnego zamrożonego eksperymentu lub opracowania metodologicznego.
- **B:** wartościowy prototyp; konkretna kontrola, poprawka albo porównanie jest potrzebne przed mocniejszym twierdzeniem.
- **C:** benchmark, demonstrator lub laboratorium hipotez; cenna funkcja kontrolna, lecz brak wykazanej nowej metody lub prawa.

To nie są oceny prawdziwości wszystkich tez ani poziomy potwierdzonej
oryginalności. Szczegółowe statusy twierdzeń pozostają w PROJECT.json.

## Zestawienie

| Projekt | Priorytet | Rzeczywista wartość i decyzja |
| --- | --- | --- |
| Genesis — jak kolejność działań staje się pamięcią | A | Najlepiej określony rdzeń matematyczny w tej grupie: skończona, wyczerpująca klasyfikacja i rozstrzygające interwencje. Dobry kandydat do zwartego opracowania metodologicznego po porównaniu z literaturą. |
| FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć | B | Wartościowe laboratorium założeń i przyczynowych kontroli pamięci. Główna narracja o genezie stałych jest silniejsza niż obecne dowody; należy rozwinąć jeden mechanizm i sprawdzić jego konieczność. |
| Hysteretic Law Decoder — przewidywanie układów z pamięcią | A | Najbardziej bezpośrednia droga do sprawdzalnej korzyści inżynierskiej: jawny stan, ablacją kontrolowany model i utrzymana przewaga po naprawie słabego porównania. |
| Dynamika na pomiarach — sprawdzian modeli poza symulacją | A | Najważniejszy pomost do danych rzeczywistych i uczciwej oceny modeli. Priorytet dotyczy rozwoju procedury eksperymentalnej, nie nowości samego NARX ani udowodnionej przewagi na wszystkich zbiorach. |
| Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru | A | Dobrze postawiony problem doboru reprezentacji, kontrola harmonicznych i możliwość abstencji. Potencjał metodologiczny wymaga porównania z ustalonymi metodami oraz danych rzeczywistych. |
| Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw | B | Mierzalne zadanie wieloperspektywowego dopasowania i wynik na oddzielonym holdoucie, ale tylko 20 elementów oraz niewystarczająca kontrola wspólnych cech i siły porównań. |
| Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami | C | Bardzo przejrzysty benchmark i hipoteza transferu w wąskiej rodzinie. Prosta normalizacja oraz podane kotwice ograniczają wagę twierdzenia o odkryciu; przydatny materiał pomocniczy. |
| Tomograf pamięci — odkrywanie ukrytej struktury | B | Interwencyjne grupowanie jest obiecujące; globalny klasyfikator ma odtworzony błąd niezmienniczości. Priorytetem jest naprawa kryterium, zanim rozszerzy się zakres deklaracji. |
| QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej | C | Rzetelny benchmark obliczeniowy i kontrola negatywna; nowego wyniku fizycznego ani przewagi metodologicznej dotąd nie wykazano. |
| MRK-RIL - język relacji i kompilator adapterów | B | Wartościowy prototyp wykonywalnych kontraktów i przenośności; potrzebne poprawne kryterium równoważności i nowy test zewnętrzny. |
| Gramatyka nieliniowa - odkrywanie i składanie reguł | B | Obiecujący mechanizm syntezy i sprawdzania zgodności lokalnych reguł, ale znany błąd kompozycji jest obowiązkową bramką przed silniejszą publikacją. |
| Strumienie relacyjne - od zdarzeń do struktury | B | Spójny prototyp rekonstrukcji z dobrze dobranymi interwencjami; generalizacja poza generator i gotowe identyfikatory pozostaje otwarta. |
| RNQL - język pytań i kontrola znaczenia | B | Obiecujący prototyp kontrolowanego języka i zasad odmowy; nie ma jeszcze pozytywnego wyniku indukcji nowych znaczeń. |
| RNQL Developmental - uczenie działania w kontekście | B | Konkretne testy pamięci kontekstowej i braku wspólnego centrum; potrzebny niezależny generator i przewaga predykcyjna nad modelem stanowym. |
| Liczby pierwsze bliźniacze - struktura, przerwy i pamięć | C | Wartościowe laboratorium falsyfikacji i reprezentacji informacji; brak potwierdzonej przewagi predykcyjnej i transferu do bramy półprzewodnika. |
| Lokalne i globalne - jak części tworzą wspólną strukturę | C | Bardzo przejrzysty benchmark i kontrprzykład logiczny, lecz bazowe tożsamości są znane, a globalny iloczyn zadany w generatorze. |

## Oceny poszczególnych projektów

## 01. Genesis — jak kolejność działań staje się pamięcią

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Najlepiej określony rdzeń matematyczny w tej grupie: skończona, wyczerpująca klasyfikacja i rozstrzygające interwencje. Dobry kandydat do zwartego opracowania metodologicznego po porównaniu z literaturą.

### Wartość naukowa

Wartość naukowa jest konkretna i warunkowa: jawna klasyfikacja niewielkiej przestrzeni reguł pamięci kolejności oraz model, w którym można oddzielić mediację przez wspólny stan od samej korelacji zachowań. To mocniejszy materiał niż pojedyncza efektowna symulacja, ponieważ da się skontrolować wszystkie przypadki zadanej klasy. Rozpoznana struktura D4 jest jednak znana, a przedstawione pliki nie ustalają nowości twierdzenia w literaturze. Najbardziej obiecujący wkład to sposób sformułowania problemu minimalnej pamięci i jego pełna kontrola obliczeniowa, nie wyprowadzenie praw fizyki.

### Podstawa oceny

Ponowna enumeracja: 512 znormalizowanych reguł, 16 łącznych, 8 nieprzemiennych, 6 minimów kosztu w klasie D4 rzędu 8. Ponowne obliczenia symboliczne potwierdziły mediację, cięcie, transplantację i opóźnienie; sprawdzono 625 stanów całkowitoliczbowych. Okres wspólnej mapy wynosi dokładnie 6.

### Ograniczenia

Binarność, centralny bit pamięci, normalizacja, łączność i koszt liczony liczbą zapisów są założeniami. Okresowa mapa nie dowodzi nieograniczonego gromadzenia pamięci. Nie wykazano fizycznego wyboru aksjomatów, statystyki wymiany cząstek ani samodostrajania stabilności.

### Następny test

Przed obejrzeniem wyników ustalić rodzinę większych alfabetów i alternatywne koszty zapisu. Sprawdzić, czy minimalne klasy i skuteczność interwencji pozostają stabilne; rozdzielić wynik zależny od metryki od niezmiennika konstrukcji.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Pełna enumeracja zadanych 512 reguł i dokładna walidacja wspólnego rejestru; nie pełna kampania run_shared_response.py.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Szersza kampania numeryczna run_shared_response.py pozostaje materiałem historycznym w source/shared/results; nie została ponowiona w tym wydaniu.

### Materiały źródłowe

- [projects/genesis-memory/audit/ASSESSMENT_PL.md](../projects/genesis-memory/audit/ASSESSMENT_PL.md)
- [projects/genesis-memory/audit/classify_binary_genesis.py](../projects/genesis-memory/audit/classify_binary_genesis.py)
- [projects/genesis-memory/source/shared/validate_exact.py](../projects/genesis-memory/source/shared/validate_exact.py)
- [projects/genesis-memory/verification/binary_classification.json](../projects/genesis-memory/verification/binary_classification.json)
- [Rejestr aktualnego odtworzenia](../projects/genesis-memory/verification/release-2026-12-08/INDEX.json)

## 02. FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Wartościowe laboratorium założeń i przyczynowych kontroli pamięci. Główna narracja o genezie stałych jest silniejsza niż obecne dowody; należy rozwinąć jeden mechanizm i sprawdzić jego konieczność.

### Wartość naukowa

Wartość leży w operacjonalizacji pamięci, rozdzieleniu jej przechowywania od użycia oraz w kontrolach pokazujących zależność wyników od architektury. Uzyskiwanie e, π, φ i trygonometrii jest czytelnym demonstratorem znanych konstrukcji matematycznych w wybranej klasie operatorów. Sam brak wpisanych rozwinięć dziesiętnych nie ustanawia odkrycia źródła stałych. Części poświęcone aktywnej pamięci, residualom i progom ponownego otwierania modelu są obiecującym kierunkiem metodologicznym, ale nie mają jeszcze jednolitej, niezależnej walidacji.

### Podstawa oceny

Świeżo odtworzono: niezmienność RETURN i LIFT po odłączeniu skalarnego odczytu FLOW; 257 punktów trygonometrycznych dla czterech rozdzielczości, z najdrobniejszym błędem około 9,83×10⁻⁹; kontrolę zmiany zegara; enumerację 6561 macierzy 2×2 z elementami 0–8, której minima w zadanej klasie mają promień Perrona równy φ. Odtworzono także kontrole algebry Genesis26A.

### Ograniczenia

Algebra J²=−I, metryka, klasa rekurencji i normalizacja zegara są wejściem. Przemienny pierścień zespolony sam nie stanowi nieprzemiennej pamięci kolejności. Rozłączenie FLOW osłabia tezę o jednej koniecznej genezie trzech stałych. Skończona enumeracja macierzy nie zastępuje dowodu dla wszystkich całkowitych współczynników.

### Następny test

Zamrozić pojedynczy model, w którym treść zachowanej historii zmienia późniejszy przepływ. Z góry zdefiniować dopuszczalne zmiany zegara, metryki i kolejności oraz wymagać, aby przewidywany niezmiennik przetrwał te interwencje i zniknął po istotnej ablacji.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Kontrole POINTED25B i Genesis26A: odłączenie FLOW, trygonometria, zegar, enumeracja macierzy i sprawdzenia algebraiczne.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełne bramki RAW_CARRY25C, COUPLED_RETURN25D i FINITE_RESOLUTION25F pozostają wynikami historycznymi; domyślny runner ich nie ponawia.

### Materiały źródłowe

- [projects/constants-flow-return/audit/ASSESSMENT_PL.md](../projects/constants-flow-return/audit/ASSESSMENT_PL.md)
- [projects/constants-flow-return/audit/audit_v025B_controls.py](../projects/constants-flow-return/audit/audit_v025B_controls.py)
- [projects/constants-flow-return/audit/constants_mathematical_controls.py](../projects/constants-flow-return/audit/constants_mathematical_controls.py)
- [projects/constants-flow-return/verification/pointed_controls.json](../projects/constants-flow-return/verification/pointed_controls.json)
- [Rejestr aktualnego odtworzenia](../projects/constants-flow-return/verification/release-2026-12-08/INDEX.json)

## 03. Hysteretic Law Decoder — przewidywanie układów z pamięcią

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Najbardziej bezpośrednia droga do sprawdzalnej korzyści inżynierskiej: jawny stan, ablacją kontrolowany model i utrzymana przewaga po naprawie słabego porównania.

### Wartość naukowa

To wartościowy prototyp identyfikacji i prognozowania układów z pamięcią. Najmocniejszym wynikiem jest utrzymanie przewagi całego modelu po skorygowaniu istotnego błędu metody odniesienia, a także możliwość interwencyjnego wyłączania mechanizmów. Obecne dowody uzasadniają dalsze badania zastosowania reprezentacji historii; nie wykazują uniwersalnego prawa materiałowego ani wyjątkowości komponentu nazywanego DNA. Szansa na pracę badawczą jest realna pod warunkiem wykonania niezależnego pomiarowego testu i porównania z mocnymi metodami przy równym budżecie.

### Podstawa oceny

Ponownie nauczono pięć modeli i odtworzono 60 prognoz, z zerową różnicą względem zapisanych predykcji. Mediana NRMSE: pełny model 0,05031; wariant bez historii po korekcie wyrazu wolnego 0,08164; pierwotny błędny wariant 0,95631. Pełny model wygrywa 52/60. Historyczna ablacja DNA ma medianę około 0,05049, czyli jego własny wkład to około 0,35% poprawy względnej mediany.

### Ograniczenia

Pięć syntetycznych światów ma osobne treningi; to nie transfer bez uczenia do nieznanego układu. Przyszłe wymuszenie jest znane. Duża część pierwotnie raportowanej przewagi wynikała z pominiętego wyrazu wolnego w baseline. Wynik pełnego modelu nie może być przypisany automatycznie pojedynczemu składnikowi DNA.

### Następny test

Zamrozić reprezentację i kryterium sukcesu, wybrać nowy obiekt pomiarowy oraz wymuszenie niedostępne podczas strojenia, a następnie porównać długą symulację z modelami pamięci o takim samym budżecie danych, parametrów i warunków początkowych.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Ponowne uczenie na pięciu syntetycznych zbiorach oraz wszystkie 60 prognoz i korekta wyrazu wolnego uczona wyłącznie na treningu; pełny model niezmieniony.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Szczegółowe ablacją rozdzielone wyniki DNA oraz inne historyczne kampanie pozostają w źródłach. Obecne uruchomienie nie dodaje nowej domeny ani pomiarów.

### Materiały źródłowe

- [projects/hysteresis-decoder/audit/ASSESSMENT_PL.md](../projects/hysteresis-decoder/audit/ASSESSMENT_PL.md)
- [projects/hysteresis-decoder/audit/reproduce_intercept_control.py](../projects/hysteresis-decoder/audit/reproduce_intercept_control.py)
- [projects/hysteresis-decoder/verification/audit_direct_intercept.json](../projects/hysteresis-decoder/verification/audit_direct_intercept.json)
- [projects/hysteresis-decoder/source/v09b/src/continuous_dna_model.py](../projects/hysteresis-decoder/source/v09b/src/continuous_dna_model.py)
- [Rejestr aktualnego odtworzenia](../projects/hysteresis-decoder/verification/release-2026-12-08/INDEX.json)

## 04. Dynamika na pomiarach — sprawdzian modeli poza symulacją

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Najważniejszy pomost do danych rzeczywistych i uczciwej oceny modeli. Priorytet dotyczy rozwoju procedury eksperymentalnej, nie nowości samego NARX ani udowodnionej przewagi na wszystkich zbiorach.

### Wartość naukowa

Największą wartością jest konfrontacja pomysłów z publicznymi pomiarami i zachowanie zarówno sukcesu, jak i nieudanego transferu. Projekt daje użyteczny warsztat porównywania reprezentacji, swobodnej symulacji oraz konserwatywnego zwiększania wymiaru. Przynajmniej część skutecznego modelu jest standardowym wielomianowym NARX; obecna dokumentacja nie uzasadnia twierdzenia o nowym prawie fizycznym ani przewadze nad najlepszymi metodami identyfikacji. Jako podstawa zamrożonego, niezależnego benchmarku ma wysoką wartość rozwojową.

### Podstawa oceny

Świeżo odtworzono 15 trajektorii zamrożonych modeli i potwierdzono brak użycia niedostępnego ogona odpowiedzi. Silverbox: RMSE około 0,379 mV na multisine i 0,654 mV na pełnym arrowhead. Cascaded Tanks: pełny wariant około 0,759 V, ablacja 0,621 V. Ponowione certyfikaty FLOOR0.8A przeszły kontrole liftu, ilorazu względem widocznej przestrzeni i przyrostu rangi.

### Ograniczenia

Nie powtórzono wyboru ani uczenia modeli MEASURED0.4. Część runnerów FLOOR0.8A odczytuje historyczne wyniki discovery; ich start nie jest niezależnym odkryciem. Negatywny rezultat zbiorników ogranicza ogólność metody. Różnych jednostek i skal błędu zbiorów nie należy bezpośrednio porównywać. Publiczna paczka wymaga osobnego pobrania oryginalnego zbioru Silverbox i uruchomienia dołączonego importera; brak tych danych w dystrybucji nie jest negatywnym wynikiem metody. Świeże kontrole wykonano na dostarczonym archiwum zawierającym dane.

### Następny test

Zaprojektować przed analizą nowy protokół pomiarowy, zamrozić mocne metody odniesienia i rozliczać długą swobodną symulację, odporność na zmianę wymuszenia oraz koszt modelu. Pełny proces selekcji i dopasowania wykonać bez dostępu do końcowego testu.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Replay 15 zapisanych modeli, interwencja w niedostępny ogon odpowiedzi oraz formalne certyfikaty FLOOR0.8A; bez ponownego dopasowania i pełnego discovery. Wykonano na pełnym oryginalnym archiwum, przed wydzieleniem Silverbox z publicznej dystrybucji.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wybór modeli MEASURED0.4 i pełne wyniki discovery FLOOR0.8A pozostają archiwalne. Konserwatywna odmowa nowej osi w surowych pomiarach to wynik zachowanej kampanii.

### Materiały źródłowe

- [projects/measured-dynamics/audit/ASSESSMENT_PL.md](../projects/measured-dynamics/audit/ASSESSMENT_PL.md)
- [projects/measured-dynamics/run_checks.py](../projects/measured-dynamics/run_checks.py)
- [projects/measured-dynamics/verification/measured_frozen_replay.json](../projects/measured-dynamics/verification/measured_frozen_replay.json)
- [projects/measured-dynamics/source/benchmark04/src/mrk_v04.py](../projects/measured-dynamics/source/benchmark04/src/mrk_v04.py)
- [Rejestr aktualnego odtworzenia](../projects/measured-dynamics/verification/release-2026-12-08/INDEX.json)

## 05. Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Dobrze postawiony problem doboru reprezentacji, kontrola harmonicznych i możliwość abstencji. Potencjał metodologiczny wymaga porównania z ustalonymi metodami oraz danych rzeczywistych.

### Wartość naukowa

Projekt odpowiada na sensowne pytanie identyfikacyjne: kiedy nowa składowa sygnału wymaga niezależnej współrzędnej fazowej, a kiedy jest harmoniczną znanego procesu. Wartość stanowi połączenie kontrolowanego residualu, transportu lokalnych opisów, oceny poza próbką i jawnej odmowy rozstrzygnięcia. To obiecujący prototyp algorytmu, lecz obecny materiał wykazuje poprawne zachowanie w przygotowanych przykładach, a nie ustaloną przewagę nad standardową analizą sygnału. Nazwa projektu nie jest twierdzeniem o powstawaniu fizycznych wymiarów przestrzeni.

### Podstawa oceny

Ponownie przeszło 15 testów jednostkowych oraz audyt matematyczny. Obliczone od nowa przykłady dały wymiar 1 dla wspólnych harmonicznych i wymiar 2 dla pary quasiokresowej, z zachowaną integralnością obliczeń.

### Ograniczenia

Brak świeżego niezależnego pomiaru i równego porównania z Fourierem, SSA lub metodami Koopmana. Cztery niezależne fazy w jednym kanale pozostają nierozstrzygnięte. Wyniki pozostałych światów i kampanii stress są historyczne; nie ponowiono ich wszystkich.

### Następny test

Zamrozić kryteria decyzji i porównać metody na nowych sygnałach z bliskimi częstościami, zmienną długością okna i kontrolowanym szumem, a następnie na pomiarze. Liczyć również fałszywe narodziny wymiaru i częstość uzasadnionej abstencji.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — 15 testów jednostkowych, niezależny audyt matematyczny i dwa świeżo obliczone światy: harmonics oraz quasi.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełny zestaw światów, stress, chirp i eksperymenty szumowe pozostają historycznymi artefaktami źródłowymi; nie stanowią nowych uruchomień tego przeglądu.

### Materiały źródłowe

- [projects/dimension-birth/audit/ASSESSMENT_PL.md](../projects/dimension-birth/audit/ASSESSMENT_PL.md)
- [projects/dimension-birth/run_checks.py](../projects/dimension-birth/run_checks.py)
- [projects/dimension-birth/source/v045/independent_audit.py](../projects/dimension-birth/source/v045/independent_audit.py)
- [projects/dimension-birth/source/v045/synthetic_experiments.py](../projects/dimension-birth/source/v045/synthetic_experiments.py)
- [Rejestr aktualnego odtworzenia](../projects/dimension-birth/verification/release-2026-12-08/INDEX.json)

## 06. Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Mierzalne zadanie wieloperspektywowego dopasowania i wynik na oddzielonym holdoucie, ale tylko 20 elementów oraz niewystarczająca kontrola wspólnych cech i siły porównań.

### Wartość naukowa

Projekt ma wartość jako eksperyment integracji danych i odtwarzania tożsamości między reprezentacjami. Wzajemne dekodowanie można oceniać konkretnym zadaniem przypisania, co pozwala zaprojektować silne kontrole. W dwóch z trzech par wzajemność poprawia rezultat względem kosztu jednokierunkowego. Materiał nie stanowi wyprowadzenia atomu ani powłok elektronowych z abstrakcyjnych relacji. Obecnie nie ustalono nowości metody względem istniejącego dopasowania wieloperspektywowego, a mała próba nie wystarcza do uogólnienia korzyści.

### Podstawa oceny

Przy zachowanym protokole 55/18/20 ponownie dopasowano dekodery na 73 rekordach rozwojowych i walidacyjnych, bez użycia 20 końcowych. Dla trzech par uzyskano 65%, 70%, 55% trafnych przypisań wzajemnych wobec 65%, 45%, 45% jednokierunkowych. Średnia wzajemna wynosi 63,33%.

### Ograniczenia

Konfiguracja elektronowa jest wejściem. Część widoków współdzieli cechy, a pojedynczy końcowy holdout ma 20 rekordów. Nie ponowiono doboru hiperparametrów, pełnego shuffle ani shell audit. Wcześniejszy prosty Ridge nie zastępuje mocnego i jednakowo starannie dostrojonego porównania.

### Następny test

Ustalić powtarzane podziały i test leave-period-out, usuwać wspólne cechy, dodawać braki oraz szum. Porównać z CCA, PLS i Ridge przy równym budżecie strojenia i podać rozrzut wyników pomiędzy podziałami.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Ponowny fit przy zamrożonych hiperparametrach i ocena końcowego holdoutu z kontrolą skrótu protokołu.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Selekcja hiperparametrów, pełne kontrole shuffle i shell oraz wcześniejszy liniowy baseline nie zostały ponowione.

### Materiały źródłowe

- [projects/atomic-multiview/audit/ASSESSMENT_PL.md](../projects/atomic-multiview/audit/ASSESSMENT_PL.md)
- [projects/atomic-multiview/source/v026d/src/core.py](../projects/atomic-multiview/source/v026d/src/core.py)
- [projects/atomic-multiview/source/v026d/config/frozen_protocol.json](../projects/atomic-multiview/source/v026d/config/frozen_protocol.json)
- [projects/atomic-multiview/verification/holdout_pairwise_identity.csv](../projects/atomic-multiview/verification/holdout_pairwise_identity.csv)
- [Rejestr aktualnego odtworzenia](../projects/atomic-multiview/verification/release-2026-12-08/INDEX.json)

## 07. Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Bardzo przejrzysty benchmark i hipoteza transferu w wąskiej rodzinie. Prosta normalizacja oraz podane kotwice ograniczają wagę twierdzenia o odkryciu; przydatny materiał pomocniczy.

### Wartość naukowa

Naukowa wartość polega na sprawdzalnym, prostym eksperymencie transferu znormalizowanego kształtu oraz uczciwym wskazaniu rodzin, w których transfer zawodzi. Mała liczba operacji ułatwia reprodukcję i użycie jako benchmarku. Sama normalizacja przez energię i odległość równowagi nie dowodzi nowości; obecny zestaw nie potwierdza ogólnej teorii wiązań ani modelu sił od podstaw. Najwłaściwsza publikacyjna rola to demonstrator ograniczonej hipotezy lub punkt odniesienia dla bardziej złożonych metod.

### Podstawa oceny

Ponowne pełne obliczenie małego modelu: kotwica wodna i 12 układów nowych/stress, w tym 5 wybranych wodorowych. Średni względny MAE dla tych pięciu wynosi 1,8929%, dla wszystkich dwunastu 14,2203%; występują błędy przekraczające 50%. Odwzorowanie samej kotwicy ma błąd numerycznie zerowy.

### Ograniczenia

Energia minimum i skala odległości celu są wejściem. S66x8 zawiera referencyjne obliczenia chemii kwantowej, nie bezpośrednie pomiary laboratoryjne. Próba jest wybrana i mała. Historyczne pole gate_result zawiera stały napis PASS; miarodajne są rzeczywiście policzone metryki, a nie ten napis.

### Następny test

Zamrozić transformację i ocenić pełny S66x8 w podziale leave-family-out. Każdej metodzie porównawczej udostępnić te same kotwice. Rozliczyć również siły, pochodne energii i błędy poza okolicą minimum, zamiast polegać wyłącznie na korelacji krzywych.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Cały mały eksperyment C9 odtworzony z konfiguracji i źródłowego JSON, wraz z negatywnymi przypadkami; stały napis PASS nie służył jako kryterium.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Dane referencyjne i wybór układów pochodzą z archiwalnej konfiguracji; nie dodano nowych cząsteczek ani niezależnego pomiaru.

### Materiały źródłowe

- [projects/molecular-shape-transfer/audit/ASSESSMENT_PL.md](../projects/molecular-shape-transfer/audit/ASSESSMENT_PL.md)
- [projects/molecular-shape-transfer/source/c9/src/agape_chemistry_c9/frozen_atlas.py](../projects/molecular-shape-transfer/source/c9/src/agape_chemistry_c9/frozen_atlas.py)
- [projects/molecular-shape-transfer/source/c9/data/sources/s66x8_2022_selected_new_molecules.json](../projects/molecular-shape-transfer/source/c9/data/sources/s66x8_2022_selected_new_molecules.json)
- [projects/molecular-shape-transfer/verification/holdout/k124_c9_new_molecule_holdout_summary.json](../projects/molecular-shape-transfer/verification/holdout/k124_c9_new_molecule_holdout_summary.json)
- [Rejestr aktualnego odtworzenia](../projects/molecular-shape-transfer/verification/release-2026-12-08/INDEX.json)

## 08. Tomograf pamięci — odkrywanie ukrytej struktury

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Interwencyjne grupowanie jest obiecujące; globalny klasyfikator ma odtworzony błąd niezmienniczości. Priorytetem jest naprawa kryterium, zanim rozszerzy się zakres deklaracji.

### Wartość naukowa

Wartościowy jest protokół aktywnego poznawania układu oraz wyraźne oddzielenie obserwacji od interwencji. Lokalna rekonstrukcja par i makrogrup zachowuje poprawność po zmianie oznaczeń, co daje konkretny rdzeń do dalszego rozwoju. Najsilniejsze pierwotne twierdzenie o klasyfikacji globalnej nie przechodzi prostej kontroli niezmienniczości. Publikacyjnie projekt należy przedstawiać jako laboratorium identyfikowalności z zachowanym kontrprzykładem; pozytywny wynik lokalny i negatywny globalny mają różny status.

### Podstawa oceny

Świeżo powtórzony oryginalny przypadek: klasy 31/31, pary 27/27, makrogrupy 27/27. Po permutacji portów [3,0,6,1,7,4,2,5], z poprawnie przepisanymi odpowiedziami i prawdą, klasy 10/31; pary i grupy nadal 27/27. Przypadek permutacji nie zawiera szumu, więc spadku nie wyjaśnia zaszumienie pomiaru.

### Ograniczenia

Generator narzuca rodzinę 8→4→2. Globalny odczyt zależy od konwencji znaków i orientacji; błąd nie został naprawiony. Wyniki szumowe 29/31 przy 1% oraz 11/31 przy 2% są archiwalne. Katalog private zawiera syntetyczną prawdę eksperymentu, nie prywatne pomiary użytkownika.

### Następny test

Zastąpić zależny od znaków opis globalny niezmienniczymi podprzestrzeniami albo orientacją ustaloną z danych. Po zamrożeniu rozwiązania sprawdzić losowe permutacje, nową rodzinę generatorów i silną aktywną metodę porównawczą, osobno raportując pary i klasy.

### Ponownie wykonane kontrole

- `python3 run_checks.py` — Powtórzenie oryginalnego przypadku oraz kontrprzykładu z bezszumową permutacją portów. Sukces runnera oznacza reprodukcję także porażki modelu.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Szersze próby z nowymi ziarnami, bezszumowy oryginał i kampania 1%/2% szumu pozostają wynikami historycznymi; nie zostały ponowione w tej ocenie.

### Materiały źródłowe

- [projects/boundary-memory-tomograph/audit/ASSESSMENT_PL.md](../projects/boundary-memory-tomograph/audit/ASSESSMENT_PL.md)
- [projects/boundary-memory-tomograph/audit/reproduce_port_permutation.py](../projects/boundary-memory-tomograph/audit/reproduce_port_permutation.py)
- [projects/boundary-memory-tomograph/verification/tomograph/audit_results.json](../projects/boundary-memory-tomograph/verification/tomograph/audit_results.json)
- [projects/boundary-memory-tomograph/audit/HISTORICAL_AUDIT_PL.md](../projects/boundary-memory-tomograph/audit/HISTORICAL_AUDIT_PL.md)
- [Rejestr aktualnego odtworzenia](../projects/boundary-memory-tomograph/verification/release-2026-12-08/INDEX.json)

## 09. QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Rzetelny benchmark obliczeniowy i kontrola negatywna; nowego wyniku fizycznego ani przewagi metodologicznej dotąd nie wykazano.

### Wartość naukowa

Wartość jest przede wszystkim weryfikacyjna: jawna kwadratura, kontrola relacji Warda i możliwość oddzielenia utraty informacji przez projekcję od własności pełnego tensora. Jest to przydatna baza do porównywania reprezentacji i sprawdzania przyszłych hipotez. Bez porównania z niezależnym kodem i analityką nie ma podstaw do przedstawiania pakietu jako nowej teorii QED. Negatywny wynik przypisania zer zeta jest wartościowym ograniczeniem hipotezy, choć w tym wydaniu nie powtórzono całej tej kampanii.

### Podstawa oceny

Ponownie wykonano 38 016 punktów kwadratury i cztery zmiany bazy. Residual pełnej tożsamości Warda wyniósł około 2,86e-16, poprzeczności 3,93e-11, a względny błąd rekonstrukcji 2,07e-7. Pełna ranga 8 spada do 7 po projekcji i wraca do 8 po przywróceniu kanału.

### Ograniczenia

Teoria QED, algebra Diraca, baza i regulatory są założeniami. Mały residual w jednym ustawieniu nie dowodzi zbieżności ani poprawności usuwania regulatorów. Ranga 8→7 jest skutkiem odrzucenia informacji. Kanoniczna warstwa zeta nie ma potwierdzonej przewagi.

### Następny test

Zamrozić kinematykę oraz metryki, a następnie porównać wyniki z niezależną implementacją i analitycznym przypadkiem kontrolnym w serii gęstości kwadratury oraz regulatorów.

### Ponownie wykonane kontrole

- `python run_checks.py` — PASS: 38 016 punktów, rangi 8/7/8, cztery zmiany bazy; zakres nie obejmuje pełnej kampanii zeta ani regulatorów.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Zachowana źródłowa kampania przypisania zer zeta ma wynik negatywny. Nie została ponownie wykonana 08.12.2026.

### Materiały źródłowe

- [projects/qed-one-loop/audit/ASSESSMENT_PL.md](../projects/qed-one-loop/audit/ASSESSMENT_PL.md)
- [projects/qed-one-loop/run_checks.py](../projects/qed-one-loop/run_checks.py)
- [projects/qed-one-loop/source/v06/src/full_one_loop_transverse_vertex.py](../projects/qed-one-loop/source/v06/src/full_one_loop_transverse_vertex.py)
- [projects/qed-one-loop/verification/one_loop_recompute.json](../projects/qed-one-loop/verification/one_loop_recompute.json)
- [Rejestr aktualnego odtworzenia](../projects/qed-one-loop/verification/release-2026-12-08/INDEX.json)

## 10. MRK-RIL - język relacji i kompilator adapterów

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Wartościowy prototyp wykonywalnych kontraktów i przenośności; potrzebne poprawne kryterium równoważności i nowy test zewnętrzny.

### Wartość naukowa

To jeden z użyteczniejszych projektów narzędziowych: deklaracje o wspólnej strukturze można przełożyć na typy, kompilację i obserwowalne działanie. Szczególnie cenne są kontrole izolacji kalibracji od holdoutu oraz odmowy dla zakazanej kolumny celu. Wartość naukowa pojawi się przy rygorystycznym porównaniu przenośności na nowych klasach modeli; obecnie dominują wartość inżynierska i metodologia testowania. Ujemny transfer fizyczny ogranicza tezę o wspólnym mechanizmie.

### Podstawa oceny

Ponownie odtworzono 63/63 słowa automatu pięciostanowego, odmowę dla złego portu, zgodność po zmianie reprezentacji, ukryte przemianowanie i wykrycie uszkodzonej krawędzi. Zmiana holdoutu nie zmienia kalibracji. Kontrprzykład potwierdza, że funkcja exact_blind_bisimulation odrzuca obserwacyjnie równoważne automaty o różnej liczbie stanów.

### Ograniczenia

Cztery porty adaptera są zadane. Test nazwany bisymulacją w praktyce wymaga izomorfizmu. Kontrola 63 słów dotyczy jednego automatu, a nie ogólnej poprawności języka. Historyczne transfery do EEG, białek i wody nie wykazały przewagi nad punktem odniesienia; nie przeliczano ich tutaj ponownie.

### Następny test

Porównywać minimalne ilorazy automatów, następnie zamrozić adapter oraz obserwable i przetestować działanie na nowej rodzinie z kontrolą przeciw prostemu modelowi stanowemu.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS: 63/63 słowa i wszystkie osiem kontroli audytu, łącznie z potwierdzeniem granicy obecnego kryterium równoważności.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wyniki EEG, białek i wody zachowano z oryginalnej kampanii; pełnego RECOMPUTE_ALL.py nie wykonano w obecnym audycie.

### Materiały źródłowe

- [projects/ril-compiler/README.md](../projects/ril-compiler/README.md)
- [projects/ril-compiler/audit/checks.py](../projects/ril-compiler/audit/checks.py)
- [projects/ril-compiler/source/v024b/src/bisimulation.py](../projects/ril-compiler/source/v024b/src/bisimulation.py)
- [projects/ril-compiler/results/release_quick_check.json](../projects/ril-compiler/results/release_quick_check.json)
- [Rejestr aktualnego odtworzenia](../projects/ril-compiler/verification/release-2026-12-08/INDEX.json)

## 11. Gramatyka nieliniowa - odkrywanie i składanie reguł

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Obiecujący mechanizm syntezy i sprawdzania zgodności lokalnych reguł, ale znany błąd kompozycji jest obowiązkową bramką przed silniejszą publikacją.

### Wartość naukowa

Projekt daje konkretną operacjonalizację budowania metajęzyka: reguły są wykonywalne, mają pochodzenie, można badać ich odwracanie oraz zgodność lokalnych reprezentacji. Pozytywny wynik na niezależnych punktach jest bardziej informacyjny niż zgodność wyłącznie na danych wyboru. Wartość ogranicza jednak niepoprawne ogólne składanie; bez naprawy nie należy przedstawiać biblioteki jako poprawnie zrealizowanego operadu. To kandydat do rozwoju metodologicznego, nie gotowe ogólne twierdzenie o gramatyce.

### Podstawa oceny

Ponownie wykonano syntezę współczynnika 3/7: 8 przykładów uczących, 2 walidacyjne, 12 nietkniętych przez wybór punktów. Uzyskano 12/12 prognoz i odwróceń. Ponownie odtworzono 6 błędów w 18 kontrolach złożenia. Osobna kontrola lokalne/globalne uzyskała 13/13 bramek i 4/4 ilustracje algebraiczne.

### Ograniczenia

Dokładne dane wymierne i ograniczona klasa rzadkich wielomianów. Błąd pierwszego slotu kompozycji pozostaje. PRIMITIVE_BORN oznacza brak wyjaśnienia przy danym budżecie. Źródłowy holdout_pairs służy wyborowi; tylko dodatkowe punkty audytu są nietkniętym testem. Sklejenie dotyczy skończonych zdarzeń i przygotowanych nakładań.

### Następny test

Naprawić wszystkie sloty składania, sprawdzić tożsamość i łączność na generowanych przykładach, a następnie ocenić na nowych danych z szumem przewidywanie oraz odmowę sklejenia przy konflikcie.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS audytu: 12/12 prognoz i odwróceń oraz oczekiwane 6/18 niepoprawnych kompozycji.
- `python independent_local_global.py` — PASS: 13/13 bramek sklejenia i 4/4 ilustracje ograniczeń zwykłej sumy.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełnych historycznych RUN_GATE.py i RUN_TESTS.py nie wykonano ponownie; dodatni wynik dawnego gate nie unieważnia kontrprzykładu kompozycji.

### Materiały źródłowe

- [projects/nonlinear-grammar/README.md](../projects/nonlinear-grammar/README.md)
- [projects/nonlinear-grammar/audit/checks.py](../projects/nonlinear-grammar/audit/checks.py)
- [projects/nonlinear-grammar/source/v025l/mrk_core/operadic_grammar.py](../projects/nonlinear-grammar/source/v025l/mrk_core/operadic_grammar.py)
- [projects/nonlinear-grammar/independent_local_global.py](../projects/nonlinear-grammar/independent_local_global.py)
- [projects/nonlinear-grammar/LOCAL_GLOBAL_PL.md](../projects/nonlinear-grammar/LOCAL_GLOBAL_PL.md)
- [Rejestr aktualnego odtworzenia](../projects/nonlinear-grammar/verification/release-2026-12-08/INDEX.json)

## 12. Strumienie relacyjne - od zdarzeń do struktury

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Spójny prototyp rekonstrukcji z dobrze dobranymi interwencjami; generalizacja poza generator i gotowe identyfikatory pozostaje otwarta.

### Wartość naukowa

Najmocniejszy element to możliwość niezależnego naruszenia kolejności, tożsamości stanów i przypisania bitu. To rozdziela warunki rekonstrukcji grafu od warunków transportu informacji. Wartość ma tu projekt testu identyfikowalności i jawna odmowa przy zbyt słabej relacji. Wynik wszystkich 24 światów potwierdza odtwarzalność w jednej rodzinie, ale nie wystarcza do ustalenia nowatorstwa metody ani wyższości nad standardową rekonstrukcją przejść.

### Podstawa oceny

Po instalacji zadeklarowanego networkx ponownie wykonano pełne 24 światy; plik prognoz jest bajtowo identyczny z archiwum. Cztery interwencje na jednym świecie potwierdzają niezmienniczość na wspólne przemianowanie oraz utratę odpowiednich własności po tasowaniu kolejności, bitów i słowników między sesjami.

### Ograniczenia

Globalnie zgodne ID stanów, segmentacja sesji i obserwowane bity są wejściem. Wszystkie światy mają jeden generator. MEMORIZATION_REJECTED dotyczy zamrożonej ograniczonej klasy reguł orbity. Liczne źródłowe PASS obejmują też integralność plików, a nie niezależne doświadczenia.

### Następny test

Zamrozić model i porównać go z macierzą przejść na niezależnym generatorze; osobno usunąć globalne ID i zmierzyć koszt uczenia zgodności między sesjami.

### Ponownie wykonane kontrole

- `python reproduce.py --full` — PASS: kontrolny świat z czterema interwencjami; 24/24 światy i bajtowa zgodność prognoz z archiwum. W pierwszej próbie brakowało deklarowanej zależności networkx; po jej instalacji test przeszedł.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełnej kampanii 312 prób szumowych oraz wszystkich wcześniejszych gate nie odtwarzano w tym audycie.

### Materiały źródłowe

- [projects/relational-streams/README.md](../projects/relational-streams/README.md)
- [projects/relational-streams/audit/audit_controls.py](../projects/relational-streams/audit/audit_controls.py)
- [projects/relational-streams/source/v029e/src/core.py](../projects/relational-streams/source/v029e/src/core.py)
- [projects/relational-streams/reproduce.py](../projects/relational-streams/reproduce.py)
- [Rejestr aktualnego odtworzenia](../projects/relational-streams/verification/release-2026-12-08/INDEX.json)

## 13. RNQL - język pytań i kontrola znaczenia

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Obiecujący prototyp kontrolowanego języka i zasad odmowy; nie ma jeszcze pozytywnego wyniku indukcji nowych znaczeń.

### Wartość naukowa

Wartość polega na sprawdzalnej ścieżce od zapisu zdania do typu, kontekstu i wykonania. Mechanizm odmowy jest lepiej określony niż luźne utożsamianie podobieństwa profili ze znaczeniem. Jednocześnie brak zatwierdzonych aliasów jest wynikiem ujemnym dla aktualnego programu indukcji semantyki. Projekt warto rozwijać w jednej wąskiej rodzinie zadań, w której można obiektywnie ocenić wykonanie i uzasadnioną odmowę.

### Podstawa oceny

Ponownie wykonana bramka 12 kandydatów daje 0 PASS / 7 ROUTE / 5 BLOCK. Angielski przykład przechodzi round-trip i wykonanie. Publiczna demonstracja polska z sześcioma syntetycznymi zdaniami działa. W historycznym PUD sama struktura daje 200/3942 unikalnych top1, a sąsiedztwo 195/3942; na PDB struktura przegrywa 403/6463 do 452/6463.

### Ograniczenia

Role składniowe są wcześniej anotowane, a słownik jest zamknięty. Bramka korzysta z zamrożonych świadectw, nie z nowego zewnętrznego korpusu. Kod pierwszych jest adresem cech. Pełnych korpusów UD i prywatnego korpusu rozmów nie uruchamiano; prywatnego korpusu nie ma w publicznym zestawie.

### Następny test

Zamrozić jedną rodzinę operacji i przygotować nowe zdania z wieloznacznością oraz brakiem kontekstu. Porównać trafność wykonania i odmowy z mocnym baseline leksykalnym, bez używania testu do awansu reguł.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS odtwarzalności: 12 kandydatów, 0 PASS / 7 ROUTE / 5 BLOCK; kontrolowany angielski round-trip i wykonanie.
- `python examples/native_public_demo.py` — Publiczny konstruktor działa na sześciu zdaniach syntetycznych; trzy wyświetlone zapytania demonstracyjne mają PASS.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wyniki pełnych korpusów UD 2.18 pochodzą z archiwum, nie z nowego biegu. Prywatny korpus nie jest częścią wydania.

### Materiały źródłowe

- [projects/rnql-language/README.md](../projects/rnql-language/README.md)
- [projects/rnql-language/reproduce.py](../projects/rnql-language/reproduce.py)
- [projects/rnql-language/source/v003/src/rnql_grounded_operator_induction/gate.py](../projects/rnql-language/source/v003/src/rnql_grounded_operator_induction/gate.py)
- [projects/rnql-language/examples/native_public_demo.py](../projects/rnql-language/examples/native_public_demo.py)
- [Rejestr aktualnego odtworzenia](../projects/rnql-language/verification/release-2026-12-08/INDEX.json)

## 14. RNQL Developmental - uczenie działania w kontekście

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Konkretne testy pamięci kontekstowej i braku wspólnego centrum; potrzebny niezależny generator i przewaga predykcyjna nad modelem stanowym.

### Wartość naukowa

Projekt formalizuje sensowny problem: ten sam skrót opisu działania może wymagać rozszczepienia, jeśli różne konteksty prowadzą do innych przyszłości. Wykonywalny świadek pozwala kontrolować tę interpretację i wskazać sytuacje, gdzie brak jednego centrum atlasu. Obecna wartość jest konceptualna i metodologiczna; zakres rodziny jest wąski i nie ma jeszcze dowodu, że dodatkowa struktura poprawia przewidywanie w niezależnej domenie.

### Podstawa oceny

Ponownie wykonano szybki świadek algebraiczny 625 stanów i okresy 3/12. Pełny bieg 0.9 ma PASS syntetyczny, BLOCK rzeczywistego sygnału oraz cały JSON identyczny z archiwum. Zachowuje 71/71 przejść, 142/142 końców i 6/6 przypadków braku wspólnego centrum.

### Ograniczenia

Pierwotne okresy 3,4,5, osiem kierunków i schemat rozszczepienia są zadane. Gałęzie 0.8 i 0.9 wykonują różne zadania. Brak próbek MIT-BIH w 0.9; WAV jest sonifikacją modelu. Pełnego 0.8 nie powtórzono. Nie jest to dowód odkrywania dowolnej algebry ani naturalnej semantyki.

### Następny test

Zbudować niezależny generator o innych okresach, geometrii i liczbie rozszczepianych relacji; porównać jakość prognozy niewidzianych śladów z klasycznym modelem stanowym przy równym budżecie pamięci.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS szybkiej algebry: 625 stanów i okresy [3,12].
- `python reproduce.py --full --version 0.9` — PASS syntetyczny / BLOCK sygnału rzeczywistego; dodatkowe porównanie całego wynikowego JSON z archiwum daje równość.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Gałąź 0.8 ma zachowane pełne źródła i rezultaty, lecz jej pełnej indukcji nie odtwarzano. Brak zmierzonych danych potwierdzających transfer.

### Materiały źródłowe

- [projects/rnql-developmental/README.md](../projects/rnql-developmental/README.md)
- [projects/rnql-developmental/reproduce.py](../projects/rnql-developmental/reproduce.py)
- [projects/rnql-developmental/source/v009/src/rnql_developmental_local_zero_fiber_learner/contextual.py](../projects/rnql-developmental/source/v009/src/rnql_developmental_local_zero_fiber_learner/contextual.py)
- [projects/rnql-developmental/source/v009/reports/results.json](../projects/rnql-developmental/source/v009/reports/results.json)
- [Rejestr aktualnego odtworzenia](../projects/rnql-developmental/verification/release-2026-12-08/INDEX.json)

## 15. Liczby pierwsze bliźniacze - struktura, przerwy i pamięć

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Wartościowe laboratorium falsyfikacji i reprezentacji informacji; brak potwierdzonej przewagi predykcyjnej i transferu do bramy półprzewodnika.

### Wartość naukowa

Cenny jest jawny kod par, kontrola odwracalności kompresji oraz konkretne testy odróżniające strukturę arytmetyczną od skutku selekcji. Tak przygotowana hipoteza może być przedmiotem badania. Obecny wynik nie potwierdza szczególnego mechanizmu półprzewodnikowego ani nowej metody przewidywania pierwszych. Wartość naukową mają także znalezione kontrprzykłady pasywności i doprecyzowanie, które oszacowania wynikają z twierdzenia Bruna, a które wymagają osobnego argumentu.

### Podstawa oceny

Ponownie odtworzono milion komórek: 00=625068, 01=168430, 10=168587, 11=37915. Na warstwie 5 udział 11 w aktywnych wynosi 0,720930, wobec średniej 0,720488 dla 20 przestawień; pozostaje 87 komórek. Bieg ponownie wykonuje root_controls.py, audit_twin_claims.py i audit_dna_sequence.py.

### Ograniczenia

Sito dostarcza pierwszość; reprezentacja jej nie przewiduje. Usunięcie 00 bez długości przerw i granic zakresu gubi informację. Wzbogacenie późnych warstw wynika głównie z selekcji. Odchylenie pierwszej warstwy nadal wymaga kontroli gęstości i sita. W 31L określenie twin może oznaczać symetryczne ±r. Brak potwierdzonego operatora fizycznej bramy i dowodu RH w tym projekcie; historyczny model AUROC nie został odzyskany.

### Następny test

Z góry ustalić jedną miarę nadwyżki ponad lokalną gęstość i ograniczenia sita, a potem sprawdzić nowe przedziały z kontrolami typu wheel. Oddzielny transfer fizyczny wymaga operatora, jednostek, mierzalnej odpowiedzi i porównania z parami niebliźniaczymi.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS odtwarzalności: nowe sito miliona komórek, sześć warstw, 20 shuffle i kontrole operatorowe; 0,720930 wobec 0,720488 w warstwie 5.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełnej siatki 500 000 i pełnej kampanii 31L nie wykonano ponownie. Nie odzyskano ani nie odtworzono historycznego modelu AUROC.

### Materiały źródłowe

- [projects/prime-pair-memory/README.md](../projects/prime-pair-memory/README.md)
- [projects/prime-pair-memory/audit/audit_dna_sequence.py](../projects/prime-pair-memory/audit/audit_dna_sequence.py)
- [projects/prime-pair-memory/audit/audit_twin_claims.py](../projects/prime-pair-memory/audit/audit_twin_claims.py)
- [projects/prime-pair-memory/audit/root_controls.py](../projects/prime-pair-memory/audit/root_controls.py)
- [projects/prime-pair-memory/results/release_quick_check.json](../projects/prime-pair-memory/results/release_quick_check.json)
- [Rejestr aktualnego odtworzenia](../projects/prime-pair-memory/verification/release-2026-12-08/INDEX.json)

## 16. Lokalne i globalne - jak części tworzą wspólną strukturę

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Bardzo przejrzysty benchmark i kontrprzykład logiczny, lecz bazowe tożsamości są znane, a globalny iloczyn zadany w generatorze.

### Wartość naukowa

To jeden z najczytelniejszych pakietów do pokazania treści i granic relacji lokalne/globalne. Jego zaletą jest dokładna arytmetyka, jawna prognoza bez lokalnych danych testowych oraz kontrprzykład rozdzielający wzajemność widmową od dodatniości. Podstawowe tożsamości są znane, dlatego aktualna wartość jest głównie metodologiczna, dydaktyczna i weryfikacyjna. Potencjalnie nowy rezultat wymagałby identyfikacji reguły składania na rodzinach, w których nie jest ona z góry narzucona.

### Podstawa oceny

Ponownie wykonano 21/21 kryteriów oryginalnych i kontrolę prognozy. Wybór q=5 oraz macierzy z pierwszych czterech lokalnych zliczeń daje błędy [0,0,0] na stopniach 5–7. Niezależne potęgowanie całkowitoliczbowe odtwarza wszystkie globalne liczności. Oryginalna bramka obejmuje 32/32 kontroli bazy i ujemną metrykę dla q=5,a=5 mimo wzajemności.

### Ograniczenia

Tylko trzy wybrane krzywe nad rozszerzeniami F5. Generator definiuje globalne zliczenie jako iloczyn lokalnych. Oryginalny wybór q używał wszystkich siedmiu obserwacji; osobny test dodany do wydania usuwa tę zależność. Nie skonstruowano dodatniej globalnej polaryzacji dla klasycznej funkcji xi. Wynik nie dowodzi, że globalna struktura jest zawsze sumą lokalnych.

### Następny test

Zamrozić wybór modelu i sprawdzić na nieznanych rodzinach rozróżnianie sumy rozłącznej, iloczynu i zależności; wymagać odmowy, gdy dane nie identyfikują jednoznacznie reguły.

### Ponownie wykonane kontrole

- `python reproduce.py` — PASS: 21/21 kryteriów, q=5 z treningu, prognoza stopni 5–7 z błędami [0,0,0], zgodność niezależnych potęg macierzy.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Nie wykonywano dodatkowej szerokiej kampanii nowych krzywych. Ten bieg odtwarza zamrożony protokół z archiwum oraz jego osobną kontrolę treningową.

### Materiały źródłowe

- [projects/global-cell-gluing/README_PL.md](../projects/global-cell-gluing/README_PL.md)
- [projects/global-cell-gluing/reproduce.py](../projects/global-cell-gluing/reproduce.py)
- [projects/global-cell-gluing/source/v022/mrk_global_zeta/experiment.py](../projects/global-cell-gluing/source/v022/mrk_global_zeta/experiment.py)
- [projects/global-cell-gluing/results/verification.json](../projects/global-cell-gluing/results/verification.json)
- [projects/global-cell-gluing/results/original_gate.json](../projects/global-cell-gluing/results/original_gate.json)
- [Rejestr aktualnego odtworzenia](../projects/global-cell-gluing/verification/release-2026-12-08/INDEX.json)

## Wspólne pytania, które warto rozwijać

**Pamięć i kolejność.** Najmocniejszy wspólny rdzeń stanowi pytanie, kiedy
aktualny opis stanu wystarcza do przewidywania przyszłości, a kiedy potrzebna
jest dodatkowa informacja o historii. Genesis daje mały problem klasyfikacyjny;
histereza i identyfikacja dynamiki pozwalają następnie sprawdzać ten problem
na ciągłych sygnałach. Przejście między nimi wymaga jawnego odwzorowania stanu,
operacji, kosztu i obserwabli.

**Lokalne i globalne.** Najbardziej obiecująca wersja intuicji brzmi: lokalny
obserwator otrzymuje ograniczenie lub projekcję struktury, a odtworzenie całości
wymaga również relacji zgodności i reguły składania. Z samych lokalnych wartości
globalność nie wynika jednoznacznie. W badanych pakietach pojawiają się różne
operacje: iloczyn w generatorze global-cell-gluing, sklejenie zgodnych map w
nonlinear-grammar i rekonstrukcja odpowiedzi brzegowych w tomografie. Nie wolno
zastępować tych operacji jednym ogólnym hasłem „suma lokalnych”. Najbliższy test
powinien porównać dwa układy o takich samych obserwacjach lokalnych, ale różnych
sprzężeniach, oraz wskazać najmniejszy pomiar rozróżniający całości.

**Liczby pierwsze bliźniacze.** Kod komórek i pamięć przerw dają poprawnie
określony obiekt badania. Analogii do bramy półprzewodnikowej brakuje jeszcze
operatora, wejścia, wyjścia, jednostek i przewidywania, które odróżniałoby ją od
samej wizualizacji. Najcenniejszy następny krok to zamrożenie miary nadwyżki
względem kontroli uwzględniającej lokalną gęstość i ograniczenia modularne oraz
sprawdzenie jej na nowych zakresach liczb. Dopiero wtedy warto projektować
osobny model fizycznego transferu.

**Metajęzyk.** Wykonywalne reguły, typy i jawna odmowa nadinterpretacji są
użytecznym kierunkiem narzędziowym. Przed wspólną tezą semantyczną trzeba
naprawić błędy kompozycji, odróżnić izomorfizm od równoważności zachowania
i pokazać generalizację do nowych struktur zdań lub niezależnego generatora.

## Zalecana kolejność dalszych prac

1. Opisać Genesis jako samodzielny problem minimalnej pamięci i sklasyfikować
   wariant z wcześniej ustaloną zmianą alfabetu albo kosztu.
2. Zamrozić protokół histerezy: uczciwy punkt odniesienia, nieznane wcześniej
   wymuszenie, nowy obiekt oraz oddzielną ablacją składnika „DNA”.
3. Porównać Dimension Birth z metodami referencyjnymi przy tym samym budżecie
   obserwacji i trudnych, bliskich częstotliwościach; dodać dane pomiarowe.
4. Potraktować słabszy wynik Cascaded Tanks jako sprawdzian transferu: opisać
   przyczynę i zaprojektować protokół, którego nie wybiera wynik testowy.
5. Naprawić dwa jawne błędy prototypów: zależność tomografu od numeracji portów
   oraz obsługę miejsc podstawienia w kompozycji gramatyki nieliniowej.

## Zmiany publikacyjne

Wydanie używa atrybucji **Agape Logos** i strony https://www.agapelogos.pl.
Autorski kod i nowe materiały mają deklarację **AGPL-3.0-or-later**; zachowano
wcześniejsze MIT i osobne licencje cudzych materiałów. Nazwisko właściciela
usunięto z tekstów, metadanych cytowania i rekurencyjnie z archiwów.

Silverbox jest importowany lokalnie z oryginalnego zbioru po sprawdzeniu SHA-256.
Publiczny pakiet pomija 17 plików zawierających pomiary; zachowuje kod,
zamrożone modele, historyczne ogony prognoz i zbiorcze wyniki. Obecne odtworzenie
naukowe wykonano na kompletnym wejściu. Odrębne notices obejmują m.in. Cascaded
Tanks, PubChem, S66x8, UCI EEG Eye State, PDB, Universal Dependencies i Psi4.

Nie należy utożsamiać zielonego testu struktury repozytorium z potwierdzeniem
naukowej interpretacji. Nowe prace można dodawać przez przygotowany szablon,
uzupełniając opis PL/EN, źródła, warunki licencji, test i ograniczenia.

## Źródła i ślad weryfikacji

Źródłem oceny są pliki wskazane przy każdym projekcie, ich oryginalny kod,
archiwalne rezultaty i aktualne indeksy `verification/release-2026-12-08/INDEX.json`.
Katalog zawiera po jednym PROJECT.json oraz PROVENANCE.json na projekt.
Sumy CHECKSUMS.sha256 odnoszą się do obecnego wydania; historyczne hashe
w materiałach źródłowych identyfikują wcześniejsze wersje.

Zasady licencyjne i dane zewnętrzne opisano w LICENSE_SCOPE.md oraz
THIRD_PARTY_NOTICES.md. Dokumenty te zawierają oficjalne adresy źródeł,
warunki i zakresy wyjątków. Niniejsza ocena nie zastępuje tekstów licencji.
