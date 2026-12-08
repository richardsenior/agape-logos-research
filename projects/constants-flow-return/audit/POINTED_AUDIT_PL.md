# Audyt projektu FLOW–RETURN–LIFT: stałe, trygonometria i pamięć

Data audytu: 15 listopada 2026. Materiał źródłowy: podłączony Google Drive. Oceniono kod i raporty; zakres niezależnych odtworzeń opisano osobno poniżej.

## 1. Identyfikacja projektu

Najbardziej bezpośrednio opisowi „z pamięci i kolejności wychodzą π, złota proporcja, e i trygonometria” odpowiada **MRK_POINTED_3PLUS1_FLOW_RETURN_MINIMAL_LIFT_AND_ENDOGENOUS_GOLDEN_SPECTRUM_v0.25B**, wraz z rozwinięciem C–F. Nie należy sprowadzać tego pytania wyłącznie do paczki Genesis26A.

[Paczka v0.25B na Drive](https://drive.google.com/file/d/1yqyURse4TePSQ4IBbob5znPnrfotllhR/view)

Raport v0.25B oraz dołączona specyfikacja v0.25A wiążą trzy odczyty:

\[
e\leftrightarrow\mathrm{FLOW},\qquad
\pi\leftrightarrow\mathrm{RETURN},\qquad
\varphi\leftrightarrow\mathrm{LIFT}.
\]

Specyfikacja opisuje również funkcje wykładnicze i trygonometryczne jako granicę składania lokalnych działań. Rdzeń v0.25B faktycznie nie wywołuje gotowych `sin`, `cos`, `exp` ani nie korzysta z cyfr tych stałych.

Numery wersji są powtarzane w różnych gałęziach archiwum. Rodzina POINTED/FLOW_RETURN → RAW_CARRY → COUPLED_RETURN → CENTER_BIRTH → FINITE_RESOLUTION nie jest automatycznie tą samą gałęzią co QUAD_HILBERT → GENESIS26A. Samo podobieństwo numerów nie dowodzi genealogii.

## 2. Zakres kontroli i odtwarzalność

### Odczytane źródła v0.25B

- `README_PL.md`, `REPORT_PL.md`, `provenance/SPEC_v0_25A.md`;
- `docs/02_TWIERDZENIE_MINIMALNEGO_LIFT_PL.md` i `docs/05_GRANICE_TWIERDZEN_PL.md`;
- `mrk_core/ring.py`, `return_observer.py`, `scale.py`, `memory.py`, `experiment.py`, `bridge.py`;
- `audit/named_invariants.py`, `audit/control_suite.py`;
- zamrożony protokół, skrypty uruchomieniowe oraz odpowiednie oryginalne testy.

Uruchomiono oryginalne `RUN_GATE.py`, które wykonuje również oryginalny zestaw kontroli. Program zakończył się kodem 0. Cztery pełne wyniki JSON były dokładnie równe danym z oryginalnego ZIP:

- `outputs/current_run/protocol_result.json`;
- `outputs/current_run/audit.json`;
- `outputs/current_run/summary.json`;
- `outputs/controls/controls.json`.

Zapis tej kontroli znajduje się w `v025B_reproduction.json`. Oryginalny gate korzysta z bibliotek NumPy i Matplotlib. Dołączony lekki audyt `audit_v025B_controls.py` wymaga wyłącznie biblioteki standardowej Pythona i skopiowanego, niezmienionego `mrk_core`.

Dla v0.25C odczytano raport, granice, kod domen, rangi predykcyjnej, zegara i testy. Uruchomiono bezpośrednio 11 oryginalnych funkcji testowych dotyczących rangi, LIFT i zegara; wszystkie przeszły. `pytest` nie był dostępny, dlatego użyto bezpośredniego wywołania testów, które nie wymagają fixture. Wynik: `v025C_selected_tests.json`.

Dla v0.25D odczytano pełny raport, granice i kluczowe pliki prymitywów, obserwowalności i LIFT. Dla v0.25E odczytano raport zachowany w proweniencji paczki F. Dla v0.25F odczytano README, granice twierdzeń i sekcję raportu o złotej proporcji. **Nie wykonywano pełnych odtworzeń D/E/F**; ustalenia o tych wersjach wynikają z raportów i wskazanego przeglądu kodu.

## 3. Co rzeczywiście generuje v0.25B

### e: granica lokalnego wzrostu

`scalar_compound(n)` oblicza

\[
\left(1+\frac1n\right)^n.
\]

To poprawna konstrukcja granicy e bez wpisywania jej wartości. Jednostkowa intensywność przyrostu i jednostkowy przedział są jednak częścią konstrukcji. Wynik nie wymaga routingu pamięci 3+1.

### Trygonometria i π: krok Cayleya w przyjętej algebrze obrotu

Klasa `Pair` reprezentuje \(x+yJ\) z relacją \(J^2=-I\). Funkcja `cayley_step(h)` tworzy

\[
C_h=\frac{1-h^2/4}{1+h^2/4}I+\frac{h}{1+h^2/4}J
=(I+hJ/2)(I-hJ/2)^{-1}.
\]

Krok zachowuje normę. Dla coraz drobniejszego kroku:

\[
C_{t/n}^{\,n}\longrightarrow e^{tJ}=\cos(t)I+\sin(t)J.
\]

Jest to rzeczywiste odtworzenie trygonometrii z działań algebraicznych. Nie jest to ukryte odczytywanie cyfr π. Założenie \(J^2=-I\), norma euklidesowa i normalizacja parametru czasu pozostają częścią modelu.

Observer akumuluje `position += h`, gdzie `h=1/n`, rejestruje przecięcia osi i pełne powroty. Połowę okresu audytor porównuje z π. Przy zmianie szybkości generatora z J na cJ w tej samej jednostce czasu półokres zmienia się w przybliżeniu na π/c. Niezmiennikiem po odpowiedniej normalizacji pozostaje geometria obrotu, a nie dowolny liczbowy okres w arbitralnym zegarze.

### Złota proporcja: widmo warunkowo wybranej pamięci

Przeszukiwana rodzina ma postać

\[
T_{a,b}=\begin{pmatrix}a&b\\1&0\end{pmatrix},\qquad a,b\in\mathbb N_0.
\]

Warunki obecności obu źródeł, \(a,b\geq1\), automorfizmu całej kraty całkowitej, \(|\det T|=1\), oraz minimalnej liczby kopii prowadzą do

\[
T=\begin{pmatrix}1&1\\1&0\end{pmatrix},\qquad
\lambda^2-\lambda-1=0.
\]

Wyprowadzenie jest poprawne w przyjętej klasie. Nie dowodzi, że każda architektura pamięci lub każdy układ fizyczny wybiera złotą proporcję.

Warunek unimodularności należy odróżnić od samej możliwości odzyskania wejścia z osiągalnego wyjścia. Macierz \(\left(\begin{smallmatrix}1&2\\1&0\end{smallmatrix}\right)\) ma wyznacznik −2, ale nadal dokładnie odwraca swoje własne wyniki forward. Ograniczeniem jest brak automorfizmu całej kraty, a nie utrata informacji na obrazie. Ponadto minimalizacja a+b przy a,b≥1 sama wybiera (1,1); kryterium unimodularności nie jest konieczne do tego konkretnego minimum. Rozróżnienie potwierdzają dołączone kontrole.

## 4. Odtworzone liczby

Ostatni poziom oryginalnej bramki: n=8192, 15 zarejestrowanych powrotów.

| Odczyt | Wynik | Błąd do referencji audytora |
|---|---:|---:|
| FLOW | 2.7181159362660465 | 1.658921929985624e−4 |
| RETURN/2 | 3.1415926574909075 | 3.901114542514961e−9 |
| LIFT po 15 powrotach | 1.618034447821682 | 4.590717870289751e−7 |

Współrzędne obrotu po jednostkowym przedziale wyniosły `(0.5403023069128109, 0.8414709841366)`, zgodnie z granicą `(cos(1), sin(1))`.

Osobne 32 kroki LIFT dały 1.618033988749859, z błędem 3.597122599785507e−14. Oryginalna kontrola 128 dodatnich nasion po 36 krokach dała maksymalny błąd 5.329070518200751e−15.

Dodatkowy audyt trygonometrii sprawdził 257 punktów w przedziale czasu [0,8]. Przy n=8192 największy błąd jednej współrzędnej względem referencyjnego sin/cos wyniósł 9.830605024463424e−9. Funkcje biblioteki `math` są tutaj wyłącznie zewnętrznym wzorcem porównania.

## 5. Najważniejsza luka: siła sprzężenia FLOW–RETURN–LIFT

Przegląd kodu ujawnił następującą architekturę:

1. `run_protocol()` wybiera prawo LIFT przed obserwowaniem trajektorii.
2. `resolution_row()` oblicza skalarny `flow_value` osobno. Wynik nie jest wejściem obrotu, carry ani LIFT.
3. Observer wykonuje z góry żądaną liczbę powrotów `level + 2`.
4. LIFT otrzymuje liczbę powrotów `len(closures)` i iteruje wcześniej wybrany operator od nasiona (1,1).
5. Nie otrzymuje amplitudy residualu ani pełnej kolejności zdarzeń obrotu jako danych wyznaczających współczynniki.
6. `PointedMemory` jest osobnym certyfikatem przenoszenia przykładowych etykiet między polami. Nie steruje obliczeniem trzech stałych.
7. Status `PASS_FLOW_RETURN_COUPLING` oznacza w `audit/named_invariants.py`, że trzy błędy zmalały między pierwszym i ostatnim poziomem. Nie jest testem współzależności kanałów po interwencji.

Interwencja w dodatkowym audycie podmieniła wynik skalarnego FLOW na 1.0. Zmieniło się wyłącznie pole `flow_value`; RETURN i LIFT pozostały identyczne. Sprzężenie RETURN→LIFT przez liczbę zdarzeń istnieje, ale nie stanowi wyprowadzenia całego prawa pamięci z treści residualu.

Algebra par \(x+yJ\) w tej implementacji jest przemienna. Stały generator używany w obrocie nie testuje istotności kolejności różnych nieprzemiennych lokalnych działań. Poprawny okres i stanowy cykl nie wystarczają do wykazania pamięci kolejności, którą można później odczytać po domknięciu.

## 6. Rozwój C–F: czego nie wolno przeoczyć

### v0.25C — rząd predykcyjny i odejście od uniwersalnego jednego carry

[Źródło v0.25C](https://drive.google.com/file/d/1hf7eygzXVw4_iT1w9CAg_q1YnZU2KT5X/view)

Definiuje \(k=\operatorname{rank}(\text{residual}\to\text{obserwowalna przyszłość})\), dopuszcza k=0,1,2,3,4 i odmowę certyfikacji, gdy dalszy horyzont ujawnia nowy kierunek. Kod używa macierzy obserwowalności zadanych dokładnych liniowych domen. Złota staje się gałęzią k=1, a nie uniwersalnym wynikiem:

| k | Dominanta scalonego LIFT |
|---:|---:|
| 0 | 1 |
| 1 | 1.618033988749895 |
| 2 | 1.839286755214161 |
| 3 | 1.927561975482925 |
| 4 | 1.965948236645486 |

Na tym etapie FLOW–RETURN daje zegar; gotowe macierze wyznaczają treść domen residualnych.

### v0.25D — macierz domeny powstaje z lokalnych reguł

[Źródło v0.25D](https://drive.google.com/file/d/1h2zOvUEltZqkqes51Ss4VpgB8HeBWG8_/view)

To rzeczywisty postęp względem C. Zamiast wpisywania całej macierzy domeny wykonuje się lokalne ścinania Q(−1), P(1), Q(−1) i wymierne impulsy sprzężenia między obręczami. Pełna mapa powrotu wynika z ich złożenia.

Przestrzeń przyszłych rozróżnień musi być domknięta przez J. Dla parzystego rzędu skalarnego r definiuje się rząd zorientowanego modułu \(\kappa_J=r/2\). Jedna aktywna relacja może mieć dwa skalarne kierunki, ale jeden zorientowany carry. Dla \(\kappa_J=1\) występuje złoty LIFT; centrum scalone rzędu dwa daje 1.839286..., a dwie niezależne relacje zachowują osobne złote gałęzie.

Pozostaje warunek zadanej gramatyki: `full_return()` wykonuje cztery kwadranty złożone z określonych ścinań. Nie jest to nowe niezależne wyznaczanie π. `ModuleLift.matrix()` nadal konstruuje pierwszy wiersz z jedynek i przesuw FIFO. Z dynamiki wyznaczany jest rząd i struktura relacji, a nie dowolne współczynniki prawa LIFT.

### v0.25E — podział pamięci aktywnej i zachowanej

[Źródło v0.25E](https://drive.google.com/file/d/1WuKYuuTEzxIx4xlSjOTpTitH5rHSHHro/view)

Raport opisuje rozstrzyganie PARALLEL/FUSED i wybór minimalnej autonomicznej przestrzeni predykcyjnej. Niewidoczne uzupełnienie jest zachowywane jako escrow z proweniencją i możliwością ponownego ujawnienia. Złota nadal należy do LIFT pojedynczego zorientowanego modułu; źródła, których przyszłość wymaga wspólnego stanu, mogą mieć inne widmo.

### v0.25F — rozdzielczość, energia i histereza aktywacji

[Źródło v0.25F](https://drive.google.com/file/d/1dofxC2oiHMQrMqquORW9rvGSjzWNpJAU/view)

F dodaje skończoną rozdzielczość portu, ograniczony model błędu, budżet sondowania i pamięci oraz decyzje SEAL/REOPEN/HOLD. Przy niepewności przecinającej próg zachowuje poprzedni stan, co tworzy histerezę.

Raport jawnie stwierdza, że **nie zmienia operatora LIFT**. Warunki aktywacji złotej gałęzi są ostrzejsze: moduł musi być kompletny orientacyjnie, wpływać na przyszłość ponad rozdzielczość i dać się energetycznie podtrzymać.

D/E/F rozwiązują więc część wcześniejszych problemów selekcji i operacyjnej aktywacji carry w określonej syntetycznej gramatyce. Nie należy przedstawiać ograniczeń C tak, jakby nie istniały dalsze wersje. Jednocześnie nie wyprowadzają nowego uniwersalnego prawa fizycznego dla e, π lub φ.

## 7. Starsze materiały π/φ nie są tym samym projektem

[RELATIONAL_PI_SEAM_EIGENWORD_FIBONACCI_SCALE_ATTRACTOR_v0.6](https://drive.google.com/file/d/1d0YdBINaDD423mbLgGbhTKUWDTZByVtq/view) przyjmuje koniec [0,π] i prefiksy \(P_L=\lfloor\pi4^L\rfloor\). Fibonacci daje φ jako granicę rekurencji, lecz testowany kanał skali wybiera medianę około 3.97655, bliżej 4 niż φ. Raport uczciwie zaznacza użycie klatek skonstruowanych pod docelowe zdarzenia i brak identyfikowalności samego π ze skończonego prefiksu.

[rhd_current_core_pi_phi_v0_01.md](https://drive.google.com/file/d/1YxF6BXhMViTkAMlKeYfCsjZT6kEUjoMv/view) wykorzystuje cyfry π/BBP i słowo Fibonacciego jako wejście. Nie wyprowadza wszystkich trzech stałych i trygonometrii.

## 8. Werdykt i sensowny następny eksperyment

Projekt zawiera poprawne konstrukcje algebraiczne, działający kod i rzeczywistą ewolucję warunków dotyczących pamięci. Szczególnie wartościowe badawczo są pytania o minimalną pamięć predykcyjną, obserwowalność, orientację oraz zachowywanie różnic ukrytych dla bieżącego observera.

Aktualny wynik uzasadnia twierdzenie: **w określonej klasie lokalnych działań i architektur pamięci odczyty zbiegają do e, π, φ oraz sin/cos**. Nie uzasadnia jeszcze twierdzenia: **same pamięć i kolejność, bez dodatkowych założeń geometrii, normalizacji i klasy operatorów, jednoznacznie wymuszają wszystkie te stałe**.

Najbardziej rozstrzygający kolejny eksperyment powinien zamrozić jedną dynamikę, z której treść residualu wpływa na przyszły przepływ i prawo LIFT, a następnie porównać historie o identycznym końcowym odczycie i identycznej liczbie powrotów, lecz różnej kolejności nieprzemiennych działań. Należy wykazać odczytywalną różnicę przyszłości, jej utratę po usunięciu pamięci i niezmienniczość bezwymiarowego wyniku po legalnej zmianie zegara. To sprawdziłoby mechanizm, którego sama zgodność trzech granic liczbowych nie rozstrzyga.

## 9. Daty zachowane w metadanych

| Materiał | Modyfikacja według Drive |
|---|---|
| RHD core π/φ | 6 lipca 2026 |
| π-seam v0.6 | 1 sierpnia 2026 |
| Pointed v0.25B | 20 sierpnia 2026, 04:08 UTC |
| Raw carry v0.25C | 20 sierpnia, 04:56 UTC |
| Coupled return v0.25D | 20 sierpnia, 06:43 UTC |
| Center birth v0.25E | 20 sierpnia, 07:44 UTC |
| Finite resolution v0.25F | 20 sierpnia, 09:36 UTC |

Są to metadane zachowane przy imporcie, nie niezależny dowód chronologii powstania teorii. Protokół B dodatkowo zawiera `frozen_at: 2026-08-20`.
