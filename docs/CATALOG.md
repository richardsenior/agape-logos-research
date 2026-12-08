# Katalog projektów

Generowany z `projects/*/PROJECT.json` przez `python tools/catalog.py`. Status wykonania nie jest oceną nowości ani dowodem prawdziwości wszystkich hipotez.

| Projekt | Rodzaj | Wartość | Weryfikacja |
| --- | --- | --- | --- |
| [Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw](../projects/atomic-multiview/README.md) | Metoda / narzędzie | Wzajemne dekodery nieliniowe i dopasowanie jeden-do-jednego dla anonimowych rekordów pierwiastków. | passed |
| [Tomograf pamięci — odkrywanie ukrytej struktury](../projects/boundary-memory-tomograph/README.md) | Prototyp badawczy | Parowanie i hierarchiczne grupowanie kanałów na podstawie odpowiedzi wielolagowych i kontrolowanych zacisków. | passed |
| [FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć](../projects/constants-flow-return/README.md) | Prototyp badawczy | Warunkowe konstrukcje e, pi, phi i trygonometrii oraz rozwój obserwowalnej pamięci residualnej. | passed |
| [Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru](../projects/dimension-birth/README.md) | Prototyp badawczy | Operacyjny wybór liczby niezależnych kordonów fazowych na podstawie residualu, transportu, testu poza próbką i kraty harmonicznej. | passed |
| [Genesis — jak kolejność działań staje się pamięcią](../projects/genesis-memory/README.md) | Prototyp badawczy | Dokładna enumeracja reguł pamięci i kontrolowane interwencje w układzie dwóch sprzężonych rejestrów. | passed |
| [Lokalne i globalne - jak części tworzą wspólną strukturę](../projects/global-cell-gluing/README.md) | Benchmark / kontrola | Odtwarzalny benchmark lokalnego i globalnego składania zliczeń punktów krzywych eliptycznych: relacyjne warstwy tensorowe, prognoza z krótkiej pamięci i kontrola rozdzielająca dualność od dodatniości. | passed |
| [Hysteretic Law Decoder — przewidywanie układów z pamięcią](../projects/hysteresis-decoder/README.md) | Prototyp badawczy | Przyczynowa prognoza odpowiedzi układu z histerezą, warunkowa na znanym przyszłym wymuszeniu. | passed |
| [Dynamika na pomiarach — sprawdzian modeli poza symulacją](../projects/measured-dynamics/README.md) | Benchmark / kontrola | Procedura wyboru reprezentacji dynamiki oraz konserwatywna bramka poszukiwania nowej osi na publicznych pomiarach. | passed |
| [Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami](../projects/molecular-shape-transfer/README.md) | Metoda / narzędzie | Przenoszenie krzywej energii dimeru z kotwicy wodnej przy zadanej energii równowagi i skali odległości celu. | passed |
| [Gramatyka nieliniowa - odkrywanie i składanie reguł](../projects/nonlinear-grammar/README.md) | Prototyp badawczy | Rzadkie dokładne reguły nieliniowe, ich złożenia i certyfikacja zgodnych lokalnych przekrojów. | partial |
| [Liczby pierwsze bliźniacze - struktura, przerwy i pamięć](../projects/prime-pair-memory/README.md) | Laboratorium hipotez | Odwracalny kod 6k±1, kontrola wielowarstwowej selekcji i kontrprzykłady operatorowe. | passed |
| [QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej](../projects/qed-one-loop/README.md) | Benchmark / kontrola | Bezpośrednia kwadratura standardowego jednopętlowego vertexu oraz odrębny test przypisania zer zeta do warstw. | passed |
| [Strumienie relacyjne - od zdarzeń do struktury](../projects/relational-streams/README.md) | Benchmark / kontrola | Rekonstrukcja grafu, geometrii i holonomii bitu z uporządkowanych sesji. | passed |
| [MRK-RIL - język relacji i kompilator adapterów](../projects/ril-compiler/README.md) | Metoda / narzędzie | Wykonywalny język zgodności modeli; typy, runtime i kontrola granicy transferu. | passed |
| [RNQL Developmental - uczenie działania w kontekście](../projects/rnql-developmental/README.md) | Prototyp badawczy | Rozszczepianie pozornie tej samej relacji, gdy obserwowane działania prowadzą do różnych przyszłości. | passed |
| [RNQL - język pytań i kontrola znaczenia](../projects/rnql-language/README.md) | Prototyp badawczy | Ograniczony język pytań oraz rozliczalny kontrakt między użyciem słowa, typem i wykonaniem. | passed |

## Granice i następne kroki

### Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw

**Wersje:** 0.26D.

**Mocne strony:** 93 rekordy fizykochemiczne i jawny podział55/18/20. Odtworzone dopasowania holdout:65%,70%,55% dla par widoków, średnio63,33%.

**Ograniczenia:** Konfiguracja elektronowa jest wejściem; nie wyprowadzono atomu z abstrakcyjnej relacji. Tylko20 rekordów końcowego holdoutu; część widoków współdzieli cechy. Nowość względem istniejącego multi-view matching nie została ustalona.

**Następny krok:** Powtarzane zamrożone podziały i leave-period-out; szum/braki danych oraz CCA/PLS/Ridge jako porównania.

**Weryfikacja:** Przy zachowanym protokole 55/18/20 ponownie dopasowano dekodery na 73 rekordach rozwojowych i walidacyjnych, bez użycia 20 końcowych. Dla trzech par uzyskano 65%, 70%, 55% trafnych przypisań wzajemnych wobec 65%, 45%, 45% jednokierunkowych. Średnia wzajemna wynosi 63,33%. Zakres niewykonany ponownie: Selekcja hiperparametrów, pełne kontrole shuffle i shell oraz wcześniejszy liniowy baseline nie zostały ponowione.

### Tomograf pamięci — odkrywanie ukrytej struktury

**Wersje:** 0.29I, 0.29J.

**Mocne strony:** Jawny kontrakt oracle oraz rozróżnienie obserwacji i interwencji. Pary i makrogrupy odtwarzane27/27 także po zmianie nazw portów.

**Ograniczenia:** Globalna klasyfikacja29J spada31/31→10/31 po samej permutacji portów. Rodzina8→4→2 i konwencja orientacji są silnie zadane. Nie naprawiono błędu gauge w tym wydaniu; dołączono kontrprzykład.

**Następny krok:** Niezmiennicze podprzestrzenie lub orientacja z danych, potem niezależny generator i silny aktywny baseline.

**Weryfikacja:** Świeżo powtórzony oryginalny przypadek: klasy 31/31, pary 27/27, makrogrupy 27/27. Po permutacji portów [3,0,6,1,7,4,2,5], z poprawnie przepisanymi odpowiedziami i prawdą, klasy 10/31; pary i grupy nadal 27/27. Przypadek permutacji nie zawiera szumu, więc spadku nie wyjaśnia zaszumienie pomiaru. Zakres niewykonany ponownie: Szersze próby z nowymi ziarnami, bezszumowy oryginał i kampania 1%/2% szumu pozostają wynikami historycznymi; nie zostały ponowione w tej ocenie.

### FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć

**Wersje:** POINTED25B, RAW_CARRY25C, COUPLED_RETURN25D, FINITE_RESOLUTION25F, GENESIS26A.

**Mocne strony:** Odtwarzalne wyjścia bez wpisania cyfr stałych do generatora. Rozróżnienie rangi predykcyjnej, pamięci zachowanej i aktywnej; jawne progi histerezy.

**Ograniczenia:** Klasa algebry, metryka, zegar i architektura LIFT są wejściem. Trzy granice nie są dowodem, że sama pamięć i kolejność jednoznacznie wybierają wszystkie stałe. POINTED25B–F i Genesis26A są odrębnymi gałęziami; nie tworzą automatycznie jednej chronologii.

**Następny krok:** Jeden zamrożony mechanizm z treścią residualu wpływającą na przyszły przepływ, interwencje w kolejność i legalne zmiany zegara.

**Weryfikacja:** Świeżo odtworzono: niezmienność RETURN i LIFT po odłączeniu skalarnego odczytu FLOW; 257 punktów trygonometrycznych dla czterech rozdzielczości, z najdrobniejszym błędem około 9,83×10⁻⁹; kontrolę zmiany zegara; enumerację 6561 macierzy 2×2 z elementami 0–8, której minima w zadanej klasie mają promień Perrona równy φ. Odtworzono także kontrole algebry Genesis26A. Zakres niewykonany ponownie: Pełne bramki RAW_CARRY25C, COUPLED_RETURN25D i FINITE_RESOLUTION25F pozostają wynikami historycznymi; domyślny runner ich nie ponawia.

### Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru

**Wersje:** 0.4.5 REVIEW.

**Mocne strony:** Jawne kontrole kolejności, energii i transportu; abstencja dla szumu/chirpu. Dwa kluczowe świadki quasiokresowy i harmoniczny odtworzono w audycie.

**Ograniczenia:** Brak ustalonej przewagi nad Fourier/SSA/Koopman. Ograniczone światy syntetyczne; realny sygnał nie był badany. Cztery fazy w jednym kanale pozostają nierozstrzygnięte.

**Następny krok:** Bliskie częstości i zaszumione nowe sygnały, porównanie przy tym samym budżecie obserwacji.

**Weryfikacja:** Ponownie przeszło 15 testów jednostkowych oraz audyt matematyczny. Obliczone od nowa przykłady dały wymiar 1 dla wspólnych harmonicznych i wymiar 2 dla pary quasiokresowej, z zachowaną integralnością obliczeń. Zakres niewykonany ponownie: Pełny zestaw światów, stress, chirp i eksperymenty szumowe pozostają historycznymi artefaktami źródłowymi; nie stanowią nowych uruchomień tego przeglądu.

### Genesis — jak kolejność działań staje się pamięcią

**Wersje:** binary classification 2026-09-21, shared-state 2026-09-21.

**Mocne strony:** Pełna enumeracja 512 reguł; sześć minimalnych reguł nieprzemiennych należy do D4. Jawne eksperymenty cięcia, transplantacji i mediacji; zachowane dokładne certyfikaty.

**Ograniczenia:** Binarność, centralna pamięć, koszt zapisu i sposób sprzężenia są założeniami. Brak dowodu fizycznej genezy cząstek, uniwersalności lub samoczynnego dostrajania stabilności.

**Następny krok:** Nowe alfabety i niezależne zaburzenia bez wyboru portów pod oczekiwany okres.

**Weryfikacja:** Ponowna enumeracja: 512 znormalizowanych reguł, 16 łącznych, 8 nieprzemiennych, 6 minimów kosztu w klasie D4 rzędu 8. Ponowne obliczenia symboliczne potwierdziły mediację, cięcie, transplantację i opóźnienie; sprawdzono 625 stanów całkowitoliczbowych. Okres wspólnej mapy wynosi dokładnie 6. Zakres niewykonany ponownie: Szersza kampania numeryczna run_shared_response.py pozostaje materiałem historycznym w source/shared/results; nie została ponowiona w tym wydaniu.

### Lokalne i globalne - jak części tworzą wspólną strukturę

**Wersje:** 0.22.0.

**Mocne strony:** Bezpośrednie zliczanie lokalnych punktów nad ciałami skończonymi, bez rekurencji w generatorze. Odtworzone 21/21 kryteriów oryginalnych i 32/32 zmian współrzędnych. Dodana prognoza stopni 5–7 z q i macierzy uczonych wyłącznie na stopniach 1–4; wszystkie błędy całkowite równe zero. Jawna kontrola negatywna: wzajemność widmowa nie wymusza dodatniej metryki.

**Ograniczenia:** Globalne liczności generatora są z definicji iloczynem lokalnych liczności; nie jest to odkrycie ogólnej reguły globalności. Oryginalny wybór q używa wszystkich siedmiu obserwacji; oryginalna ablacja warstw jest warunkową rekonstrukcją. Dodana kontrola treningowa oddzielnie usuwa tę zależność. Tylko trzy wybrane krzywe nad rozszerzeniami F_5 i trzy stopnie prognozy. Podstawowe tożsamości rekurencji, iloczynów tensorowych i polaryzacji są znane; nowości matematycznej nie wykazano. Brak globalnego certyfikatu dodatniości dla klasycznej funkcji xi; brak dowodu RH.

**Następny krok:** Zamrozić dobór modeli i sprawdzić rozpoznawanie sumy, produktu oraz odmowę identyfikacji na nowych rodzinach krzywych, z całym preprocessingiem ograniczonym do treningu.

**Weryfikacja:** Ponownie wykonano 21/21 kryteriów oryginalnych i kontrolę prognozy. Wybór q=5 oraz macierzy z pierwszych czterech lokalnych zliczeń daje błędy [0,0,0] na stopniach 5–7. Niezależne potęgowanie całkowitoliczbowe odtwarza wszystkie globalne liczności. Oryginalna bramka obejmuje 32/32 kontroli bazy i ujemną metrykę dla q=5,a=5 mimo wzajemności. Zakres niewykonany ponownie: Nie wykonywano dodatkowej szerokiej kampanii nowych krzywych. Ten bieg odtwarza zamrożony protokół z archiwum oraz jego osobną kontrolę treningową.

### Hysteretic Law Decoder — przewidywanie układów z pamięcią

**Wersje:** 0.9B.

**Mocne strony:** Odtworzono 60 prognoz syntetycznych; pełny model nadal wygrywa po korekcie słabego baseline. Jawna separacja dyskretnej trasy od ciągłego stanu i wag.

**Ograniczenia:** Uczenie osobno na każdym z pięciu światów; nie transfer zero-shot. Źródłowy baseline bez historii pomija wyraz wolny. Audyt go koryguje bez zmiany wag. Wpływ samego DNA jest mały: około 0,35% względem ablacji.

**Następny krok:** Zamrożony test na nowym wymuszeniu i obiekcie, z poprawnym baseline i takim samym budżetem danych.

**Weryfikacja:** Ponownie nauczono pięć modeli i odtworzono 60 prognoz, z zerową różnicą względem zapisanych predykcji. Mediana NRMSE: pełny model 0,05031; wariant bez historii po korekcie wyrazu wolnego 0,08164; pierwotny błędny wariant 0,95631. Pełny model wygrywa 52/60. Historyczna ablacja DNA ma medianę około 0,05049, czyli jego własny wkład to około 0,35% poprawy względnej mediany. Zakres niewykonany ponownie: Szczegółowe ablacją rozdzielone wyniki DNA oraz inne historyczne kampanie pozostają w źródłach. Obecne uruchomienie nie dodaje nowej domeny ani pomiarów.

### Dynamika na pomiarach — sprawdzian modeli poza symulacją

**Wersje:** MEASURED0.4, FLOOR0.8A.

**Mocne strony:** Rzeczywiste benchmarki Silverbox i Cascaded Tanks oraz jawna syntetyczna kontrola Bouc–Wena. Sukces Silverbox i negatywny test zbiorników zachowano razem. 0.8A odmawia narodzin nowej osi w niezmodyfikowanych pomiarach, przy dodatnich kontrolach.

**Ograniczenia:** Wybrany Silverbox jest wielomianowym NARX; brak dowodu nowego prawa fizycznego. Cascaded Tanks wypada gorzej niż ablacją; wynik częściowy. 0.8A jest retrospektywny, a część runnerów korzysta z zapisanych wyników discovery.

**Następny krok:** Niezależny protokół porównawczy i własny obiekt pomiarowy; błąd długiej symulacji i koszt modelu.

**Weryfikacja:** Świeżo odtworzono 15 trajektorii zamrożonych modeli i potwierdzono brak użycia niedostępnego ogona odpowiedzi. Silverbox: RMSE około 0,379 mV na multisine i 0,654 mV na pełnym arrowhead. Cascaded Tanks: pełny wariant około 0,759 V, ablacja 0,621 V. Ponowione certyfikaty FLOOR0.8A przeszły kontrole liftu, ilorazu względem widocznej przestrzeni i przyrostu rangi. Zakres niewykonany ponownie: Wybór modeli MEASURED0.4 i pełne wyniki discovery FLOOR0.8A pozostają archiwalne. Konserwatywna odmowa nowej osi w surowych pomiarach to wynik zachowanej kampanii.

### Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami

**Wersje:** K124.C9.

**Mocne strony:** Mały, w pełni przejrzysty algorytm i zewnętrzne referencyjne obliczenia S66x8. Dobry wynik na pięciu wybranych układach wodorowych i jawne porażki dla innych rodzin.

**Ograniczenia:** E(re) i re celu są podane; nie jest to ab initio force field. Źródłowy status PASS jest stałym napisem, dlatego używać metryk liczbowych. Mały wybrany podzbiór benchmarku; brak dowodu szerokiej nowości.

**Następny krok:** Pełny S66x8, leave-family-out, identyczna liczba kotwic dla baseline; również siły/pochodne.

**Weryfikacja:** Ponowne pełne obliczenie małego modelu: kotwica wodna i 12 układów nowych/stress, w tym 5 wybranych wodorowych. Średni względny MAE dla tych pięciu wynosi 1,8929%, dla wszystkich dwunastu 14,2203%; występują błędy przekraczające 50%. Odwzorowanie samej kotwicy ma błąd numerycznie zerowy. Zakres niewykonany ponownie: Dane referencyjne i wybór układów pochodzą z archiwalnej konfiguracji; nie dodano nowych cząsteczek ani niezależnego pomiaru.

### Gramatyka nieliniowa - odkrywanie i składanie reguł

**Wersje:** 0.25K, 0.25L.

**Mocne strony:** Nowa reguła 3/7 trafia 12/12 punktów Jawny rejestr kompozycji i pochodzenia 13 kontroli sklejenia i odmowy przy konflikcie

**Ograniczenia:** Znany błąd składania pierwszego slotu Ograniczony budżet syntezy Syntetyczne nakładania i dane wymierne Historyczny holdout służy też walidacji

**Następny krok:** Naprawić wszystkie sloty kompozycji; niezależny test i szum.

**Weryfikacja:** Ponownie wykonano syntezę współczynnika 3/7: 8 przykładów uczących, 2 walidacyjne, 12 nietkniętych przez wybór punktów. Uzyskano 12/12 prognoz i odwróceń. Ponownie odtworzono 6 błędów w 18 kontrolach złożenia. Osobna kontrola lokalne/globalne uzyskała 13/13 bramek i 4/4 ilustracje algebraiczne. Zakres niewykonany ponownie: Pełnych historycznych RUN_GATE.py i RUN_TESTS.py nie wykonano ponownie; dodatni wynik dawnego gate nie unieważnia kontrprzykładu kompozycji.

### Liczby pierwsze bliźniacze - struktura, przerwy i pamięć

**Wersje:** DNA-audit-2026-11-16, 0.31B, 0.31L.

**Mocne strony:** Niezależne sito i 20 kontroli kolejności Zachowanie przerw i genealogii Precyzyjne granice pasywności i dodatniości

**Ograniczenia:** Wzrost 11 wyjaśnia w dużej mierze selekcja Brak dowodu RH i modelu fizycznej bramy Historyczny protokół AUROC nieodzyskany

**Następny krok:** Nadwyżka struktury ponad lokalne sito i trend; zamrożony operator dla hipotezy bariery.

**Weryfikacja:** Ponownie odtworzono milion komórek: 00=625068, 01=168430, 10=168587, 11=37915. Na warstwie 5 udział 11 w aktywnych wynosi 0,720930, wobec średniej 0,720488 dla 20 przestawień; pozostaje 87 komórek. Bieg ponownie wykonuje root_controls.py, audit_twin_claims.py i audit_dna_sequence.py. Zakres niewykonany ponownie: Pełnej siatki 500 000 i pełnej kampanii 31L nie wykonano ponownie. Nie odzyskano ani nie odtworzono historycznego modelu AUROC.

### QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej

**Wersje:** 0.6.

**Mocne strony:** Odtwarzalne residuale Warda i jawna baza ośmiu tensorów. Zachowany negatywny wynik mocnej hipotezy uprzywilejowania kanonicznej kolejności zer.

**Ograniczenia:** Algebra Diraca, QED i regulatory są zadane; nie wyłoniły się z MRK. Spadek rangi8→7 po usunięciu kanału diagonalnego jest skutkiem projekcji. Nowość odkrywcza nie jest potwierdzona; status benchmarku obliczeniowego.

**Następny krok:** Porównanie z niezależną implementacją/analityką i kontrola regulatorów.

**Weryfikacja:** Ponownie wykonano 38 016 punktów kwadratury i cztery zmiany bazy. Residual pełnej tożsamości Warda wyniósł około 2,86e-16, poprzeczności 3,93e-11, a względny błąd rekonstrukcji 2,07e-7. Pełna ranga 8 spada do 7 po projekcji i wraca do 8 po przywróceniu kanału. Zakres niewykonany ponownie: Zachowana źródłowa kampania przypisania zer zeta ma wynik negatywny. Nie została ponownie wykonana 08.12.2026.

### Strumienie relacyjne - od zdarzeń do struktury

**Wersje:** 0.29E.

**Mocne strony:** Odtworzono 24/24 zapisane światy Nowe interwencje kolejności i nazw Jawne odmowy przy niewystarczającej relacji

**Ograniczenia:** Globalne ID stanów i segmentacja są wejściem Jedna syntetyczna rodzina Ograniczony język reguł orbity

**Następny krok:** Niezależna rodzina bez globalnych ID; porównanie z macierzą przejść.

**Weryfikacja:** Po instalacji zadeklarowanego networkx ponownie wykonano pełne 24 światy; plik prognoz jest bajtowo identyczny z archiwum. Cztery interwencje na jednym świecie potwierdzają niezmienniczość na wspólne przemianowanie oraz utratę odpowiednich własności po tasowaniu kolejności, bitów i słowników między sesjami. Zakres niewykonany ponownie: Pełnej kampanii 312 prób szumowych oraz wszystkich wcześniejszych gate nie odtwarzano w tym audycie.

### MRK-RIL - język relacji i kompilator adapterów

**Wersje:** 0.24A, 0.24B.

**Mocne strony:** Nowy automat i 63/63 słowa Jawny kontrakt danych i typów Rozdzielenie schematu od mechanizmu

**Ograniczenia:** Ewaluator izomorfizmu nazwany bisymulacją Cztery porty adaptera narzucone Empiryczny transfer mechanizmu niepotwierdzony

**Następny krok:** Minimalizować automaty przed porównaniem; zewnętrzny adapter i kontrola transferu.

**Weryfikacja:** Ponownie odtworzono 63/63 słowa automatu pięciostanowego, odmowę dla złego portu, zgodność po zmianie reprezentacji, ukryte przemianowanie i wykrycie uszkodzonej krawędzi. Zmiana holdoutu nie zmienia kalibracji. Kontrprzykład potwierdza, że funkcja exact_blind_bisimulation odrzuca obserwacyjnie równoważne automaty o różnej liczbie stanów. Zakres niewykonany ponownie: Wyniki EEG, białek i wody zachowano z oryginalnej kampanii; pełnego RECOMPUTE_ALL.py nie wykonano w obecnym audycie.

### RNQL Developmental - uczenie działania w kontekście

**Wersje:** 0.8, 0.9.

**Mocne strony:** Świeżo odtworzony pełny witness 0.9 71/71 przejść i 6/6 brakujących centrów Jawna granica danych rzeczywistych

**Ograniczenia:** Ustalona klasa rzędów, kierunków i algebry Brak pomiaru MIT-BIH w 0.9 Wersje 0.8 i 0.9 badają różne zadania

**Następny krok:** Nowa rodzina stanów i działań poza szablonem oraz porównanie z modelem stanowym.

**Weryfikacja:** Ponownie wykonano szybki świadek algebraiczny 625 stanów i okresy 3/12. Pełny bieg 0.9 ma PASS syntetyczny, BLOCK rzeczywistego sygnału oraz cały JSON identyczny z archiwum. Zachowuje 71/71 przejść, 142/142 końców i 6/6 przypadków braku wspólnego centrum. Zakres niewykonany ponownie: Gałąź 0.8 ma zachowane pełne źródła i rezultaty, lecz jej pełnej indukcji nie odtwarzano. Brak zmierzonych danych potwierdzających transfer.

### RNQL - język pytań i kontrola znaczenia

**Wersje:** 0.1, 0.2.1, 0.3.

**Mocne strony:** Wykonywalna składnia i typy Realny archiwalny eksperyment UD Jawna odmowa awansu bez świadectw

**Ograniczenia:** Zamknięty słownik, role UD podane Brak ogólnej przewagi samej struktury 0/12 nowych aliasów przeszło wszystkie bramki Prywatny korpus 10k celowo wyłączony

**Następny krok:** Nowe zdania z wieloznacznością i test poprawnego wykonania konkretnej rodziny pytań.

**Weryfikacja:** Ponownie wykonana bramka 12 kandydatów daje 0 PASS / 7 ROUTE / 5 BLOCK. Angielski przykład przechodzi round-trip i wykonanie. Publiczna demonstracja polska z sześcioma syntetycznymi zdaniami działa. W historycznym PUD sama struktura daje 200/3942 unikalnych top1, a sąsiedztwo 195/3942; na PDB struktura przegrywa 403/6463 do 452/6463. Zakres niewykonany ponownie: Wyniki pełnych korpusów UD 2.18 pochodzą z archiwum, nie z nowego biegu. Prywatny korpus nie jest częścią wydania.

