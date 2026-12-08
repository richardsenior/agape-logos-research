# RAPORT MRK v0.24B

## 1. Cel

Celem bramki było przejście od ręcznie pisanych adapterów v0.24A do kompilatora zdolnego przyjąć nowy filar bez zmiany jądra MRK‑RIL 1.0. Drugi cel był trudniejszy: odróżnić wspólną reprezentację od rzeczywistego transferu operatora.

Bramka została zaprojektowana tak, aby mogła zakończyć się metodologicznym PASS i jednocześnie mechanistycznym wynikiem ujemnym. Jest to konieczne, ponieważ wymuszanie dodatniego transferu prowadziłoby do dopasowania filarów do oczekiwanej teorii.

## 2. Dziedziczenie i freeze

Specyfikacja MRK‑RIL 1.0 jest bajtowo identyczna z v0.24A. SHA‑256 pakietu upstream:

```text
a1304310f9cac466971152dccd2d9ddf90deeabc2bedadb4a9b4d7b20a53dd86
```

Protocol seal v0.24B:

```text
4fdf9617c6c4fdf8053abbcb461c8cecf1ff93e908b049d6fceb9a6605fc381c
```

Seal obejmuje protokół, specyfikację języka, schemat kompilatora, adaptery, formalne holdouty i kod ewaluatora. Klucz ukrytego izomorfizmu jest z niego wyłączony.

## 3. Kontrakt kompilatora

Specyfikacja źródłowa zawiera:

- identyfikator i filar;
- poziom dowodu oraz granicę roszczeń;
- typ `finite_machine` albo `relational_stream`;
- źródło danych i loader;
- dwa programy współrzędnych z zamkniętego alfabetu AST;
- podział kalibracja/development/holdout;
- regułę grupowania i kolejności;
- listę zakazanych kolumn;
- dokładnie trzy prymitywy rdzenia.

Kompilator nie przyjmuje dowolnego kodu Python. Wyrażenia są ograniczone do jawnego AST: `column`, `const`, działania arytmetyczne, `abs`, `log`, `log1p`, `sin`, `cos` i `wrap_pi`.

Kalibracja używa mediany i MAD wyłącznie na segmencie kalibracyjnym:

\[
z_i=\frac{x_i-\operatorname{median}(x)}{1.4826\operatorname{MAD}(x)}.
\]

Port jest wyznaczany przez dwie relacje znakowe. Powstaje wspólny czterostanowy szkielet `V4`, ale jego identyczność jest **wytworem kompilatora** i nie może być uznana za dowód wspólnego mechanizmu.

## 4. Kontrole kompilatora

Odrzucono osiem klas błędu:

1. użycie zakazanej etykiety celu;
2. modyfikację alfabetu prymitywów;
3. przejście do nieznanego stanu;
4. nakładające się splity;
5. dodatkowe niejawne pole schematu;
6. żądanie `EXTEND`;
7. wyjście ścieżki poza katalog pakietu;
8. niedozwolony opcode AST.

Wszystkie poprawne adaptery skompilowały się deterministycznie i nie dotknęły zakazanych pól.

## 5. Formalny challenge

Źródłem jest zakorzeniony automat działania grupy dihedralnej `D4` przez prawostronne mnożenie generatorami obrotu i odbicia. Obserwator rozpoznaje tylko identyczność.

Dokładny holdout ukrywa wszystkie nazwy stanów i działań. Near miss zmienia jedną krawędź. Oba automaty mają osiem minimalnych klas, dlatego prosty test liczby stanów nie potrafi ich rozdzielić.

Ewaluator buduje mapę od korzenia i wymaga zachowania:

\[
O(s)=O'(\phi(s)),
\]

\[
\phi(\delta(s,a))
=
\delta'(\phi(s),\psi(a)).
\]

Dokładny nośnik przeszedł, near miss został odrzucony. Po odpieczętowaniu odzyskane mapy były identyczne z kluczem.

## 6. Adaptery strumieniowe

### 6.1 EEG

- 14 980 ramek;
- kalibracja 8988, development 2996, holdout 2996;
- współrzędne `O1-O2` i `T7-T8`;
- `eyeDetection` jest zakazane i nie zostało użyte.

### 6.2 Białka

Z 11 lokalnych plików PDB/mmCIF wyprowadzono 1808 par kątów `phi/psi`. Splity są rozdzielone po identyfikatorze struktury, więc nie ma przejść pomiędzy białkami.

- kalibracja: 959 stanów, 955 przejść;
- development: 238 stanów, 235 przejść;
- holdout: 611 stanów, 607 przejść.

### 6.3 Woda

Użyto 2910 stanów wcześniejszego modelu rotora. Współrzędne:

\[
\operatorname{wrap}(\theta_L-\theta_G),
\qquad
\log(amp_L\rho_L).
\]

Podział jest ekstrapolacją względem `R_OO`: 61 grup kalibracyjnych, 20 development i 20 holdout. Poziom dowodu pozostaje `PROJECT_DERIVED`.

## 7. Semantyka runtime

Dla strumienia każdy kolejny stan tworzy symbol typowany:

```text
Qxy_TO_Quv
```

`ROUTE` wymaga tego samego `sequence_id` i rosnącej pozycji. Próba odwrócenia czasu albo przeskoku między białkami/odległościami jest blokowana.

`RECHART` stosuje odwracalne mapy afiniczne i zamianę osi. Port i współrzędne kanoniczne pozostają niezmienione.

`WRITE` wykonuje jawną zmianę jednej współrzędnej. W danych pomiarowych jest to interwencja syntetyczna na zmierzonym wejściu, nie fizyczne pobudzenie układu.

Łącznie wykonano 19631 tras, 78816 zmian chartu i 3072 zapisów bez naruszeń.

## 8. Definicja empirycznej próby bisymulacji

Dokładna bisymulacja ma sens dla skończonych deterministycznych automatów. Dla danych szumowych użyto zamrożonego odpowiednika probabilistycznego.

Macierz źródłowa jest uczona wyłącznie na kalibracji EEG. Dla każdego stanu porównywane są rozkłady następnego portu przez dywergencję Jensena–Shannona. Odległość musi mieścić się w tolerancji wyprowadzonej z development EEG.

Samo podobieństwo rozkładów nie wystarcza. Dodano null bezwładności:

\[
P_0(j\mid i)=
\begin{cases}
p_{stay},&j=i,\\
\frac{1-p_{stay}}{3},&j\neq i.
\end{cases}
\]

Operator źródłowy musi mieć dodatnią, dolnie ograniczoną przewagę nad tym nullem. Zapobiega to certyfikacji dwóch układów tylko dlatego, że oba rzadko zmieniają stan.

## 9. Wyniki empiryczne

### 9.1 Kontrola dodatnia

Development EEG spełnił wszystkie kryteria. JSD wyniosła 0.055246, a zysk nad bezwładnością 0.096979 bit/przejście z CI [0.062563, 0.130571].

### 9.2 Holdout EEG

JSD wzrosła do 0.078459, ponad próg 0.065246. Przewaga nad nullem stała się ujemna. Nie certyfikowano nawet stabilności operatora w obrębie jednego zbioru EEG.

### 9.3 Białka

Białka wykazały bardzo stabilne własne przejścia: JSD kalibracja–holdout 0.012846. Odległość od EEG wyniosła jednak 0.233120; klasyfikacja: `STABLE_TARGET_OPERATOR_MISMATCH`.

### 9.4 Woda

Woda była pozornie najbliżej progu: 0.066281 przy progu 0.065246. Operator EEG przegrał jednak z nullem bezwładności, a cały bootstrap CI pozostawał poniżej zera. To jest właściwa ujemna kontrola przeciw podobieństwu wynikającemu z długich odcinków bez zmiany portu.

## 10. Interpretacja dla jądra relacyjnego

W kampanii v0.23 kolejność była traktowana jako podstawowy nośnik procesu. v0.24B pokazuje, że surowa kolejność próbek zawiera przynajmniej trzy składniki:

\[
\text{przejście obserwowane}
=
\text{prawo relacyjne}
+
\text{bezwładność/proper time}
+
\text{chart i próbkowanie filaru}.
\]

Jeżeli porównujemy całe macierze przejść, składnik czasu przebywania może dominować. Dlatego kolejny kandydat na wspólny operator musi być odporny na:

- zmianę częstości próbkowania;
- długość plateau w jednym stanie;
- nierówną zajętość portów;
- odwracalne przemapowanie chartu;
- różne skale czasu między filarami.

Najbardziej naturalnym kierunkiem jest przejście od stanów do **innowacji relacyjnych**, czyli zdarzeń zmiany i ich warunkowej kolejności, ale dopiero po zamrożeniu nulli i metryki.

## 11. Blindness i ograniczenia

Formalny challenge jest obliczeniowo zaślepiony względem ukrytej mapy. Empiryczny replay nie jest niezależnie administrowanym blindem. Identyfikatory zbiorów i część eksploracyjnych podsumowań były znane przed finalnym uruchomieniem. Dlatego wynik empiryczny ma status `POST_EXPLORATORY_PROTOCOL_SEALED_REPLAY_NOT_INVESTIGATOR_BLIND`.

Osobny wariant `4HHB + 1AKE` został zapieczętowany, lecz nie wykonany. Środowisko utrwaliło `4HHB.cif`, ale zablokowało zapis `1AKE` na warstwie MIME. Ponieważ zamrożony protokół wymagał obu wpisów, nie przeprowadzono selektywnej analizy jednego pliku. Status: `NOT_EXECUTED__EXCLUDED_FROM_GATE_AND_MECHANISM_VERDICT`.

Ponadto:

1. białka reprezentują statyczne trajektorie po szkielecie, nie dynamikę czasową;
2. woda pochodzi z modelu projektowego;
3. operator EEG jest bardzo prostym modelem Markowa pierwszego rzędu;
4. wspólny czterostanowy szkielet jest narzucony przez kompilator;
5. brak PASS nie dowodzi braku głębszego wspólnego prawa — odrzuca tylko ten zamrożony operator.

## 12. Reprodukowalność

- kompilator: 6 poprawnych adapterów;
- bramka: 49/49;
- kontrole: 19/19;
- obowiązki: 36/36;
- testy automatyczne: 1899 passed;
- determinizm: 17/17;
- source operator SHA‑256: `39eb1a380a970d1cdf91800e086a893ca202f6eb586626bbf76ec0329b4977e5`;
- compiled bundle SHA‑256: `78e88b7e493df999e33071433fdd2a2da57d6c8e07b9def127a0b2b7cc6276e4`;
- protocol seal: `4fdf9617c6c4fdf8053abbcb461c8cecf1ff93e908b049d6fceb9a6605fc381c`.

## 13. Decyzja

Kompilator adapterów oraz ewaluator blind bisimulation mogą zostać przyjęte do wspólnego jądra narzędziowego MRK. Nie ma podstaw do przyjęcia zamrożonego operatora EEG jako wspólnego prawa filarów.

Następna bramka powinna odkrywać operator dopiero po jawnej eliminacji nullu bezwładności i następnie testować go na naprawdę zewnętrznym, zapieczętowanym holdoucie.
