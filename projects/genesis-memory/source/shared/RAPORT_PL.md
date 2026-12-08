# MRK / Genesis: interwencja przez wspólny stan pamięci 2–3
## Badanie wykonane 21 września 2026

## Wniosek i zakres

**W nowej, jawnej realizacji nakładających się pamięci rozstrojenie jednej części przechodzi przez wspólny rejestr i zmienia prywatny stan drugiej.** Odtwarzanie niezaburzonej historii tego rejestru usuwa odpowiedź; przeszczepienie historii zaburzonej odtwarza ją bez ponownego zaburzania nadawcy. Wynik istnieje przed normalizacją i pozostaje widoczny w ilorazach składników odbiorcy.

Dla kanonicznego połączenia wybranych wcześniej generatorów pełny operator spełnia dokładnie T⁶=I. Nie trzeba tłumić amplitud ani dobierać siły przyciągania. Jest to jednak stabilność neutralna, nie przyciąganie: zaburzenie nie zostaje wymazane, lecz po sześciu krokach wraca. Nie wyprowadzono statystyki wymiany, masy, przestrzennej lokalizacji ani autonomicznego wyboru topologii.

**Nowym założeniem jest współdzielenie jednego fizycznie aktualizowanego rejestru oraz kolejność dwóch mikrooperacji.** Nie należy przedstawiać tego jako wyniku samorzutnego znalezienia sprzężenia przez niezmodyfikowany Genesis. Reguły lokalnych operatorów pochodzą z wcześniej badanego generatora pamięci; nowy eksperyment testuje zaproponowane przez użytkownika nakładanie warstw zamiast niezależnego iloczynu tensorowego.

## 1. Pochodzenie i odtworzenie źródeł

Bezpośrednio odczytano oryginalne `src/mrk_v026a.py` z wewnętrznego archiwum `MRK_GENESIS_3PLUS1_ARITHMETIC_META_KERNEL_PRIME_SPECTRUM_COMPILER_v0_26A.zip`, znajdującego się w `part 1 - 2026.08.14-2026.08.25.zip`. Bieżące porównanie bajtów potwierdziło identyczność z kopią poprzedniego audytu.

SHA256 źródła:

`30d406666f58a8c439e5be7e22c30428e1dd1795c68316e531f242e10a8baeae`

Ponownie uruchomiono 19 oryginalnych testów jednostkowych: wszystkie przeszły. W tym badaniu nie uruchamiano całej historycznej kampanii fizycznej ani wszystkich rozgałęzień projektu. Log: `results/native_tests.log`. Pochodzenie: `verified_provenance.json`.

Użyto oryginalnej funkcji `search_minimal_projective_memory()` dla wymiaru dwa. Jej kryteria — binarność wpisów, prymitywność, wyznacznik ±1, wzrost, minimalna liczba niezerowych wpisów, następnie minimalny promień spektralny — ponownie zastosowano do wszystkich 512 macierzy 3×3. Znaleziono 78 dopuszczalnych macierzy i sześć minimalnych, równoważnych zapisów wybranej klasy. Rozszerzenie 2→3 jest odziedziczonym prototypem poprzedniej odpowiedzi, nie funkcją natywnie odkrywającą nowe wymiary.

Otrzymano:

\[
F_2=\begin{pmatrix}0&1\\1&1\end{pmatrix},\qquad
F_3=\begin{pmatrix}0&0&1\\1&0&0\\1&1&0\end{pmatrix},\qquad
G_3=F_3^{-1}=\begin{pmatrix}0&1&0\\0&-1&1\\1&0&0\end{pmatrix}.
\]

Dane: `results/generators.json`. Minus w G₃ jest konsekwencją odwrócenia sumowania. Nie jest narzuconą fazą wymiany cząstek.

## 2. Nowa realizacja: jeden rejestr, nie dwie niezależne kopie

Pełny stan ma cztery składniki:

\[
s=(x,m,y,z).
\]

Pierwsza część korzysta z `(x,m)`, druga z `(m,y,z)`. `m` jest tym samym aktualizowanym wpisem, a nie dwoma równymi odczytami dwóch niezależnych komórek. Liczba stopni swobody wynosi 2+3−1=4. Dla kontroli bez sprzężenia użyto osobnych `m_A,m_B`, co daje pięć składników.

Pierwsza mikrooperacja A:

\[
(x,m)\mapsto(m,x+m),
\]

pozostawia y,z bez zmian. Druga B, wykonywana na aktualnym rejestrze:

\[
(m,y,z)\mapsto(y,z-y,m),
\]

pozostawia prywatny składnik x bez zmian. Jeden pełny krok to A, a następnie B:

\[
\boxed{(x,m,y,z)\mapsto(m,y,z-y,x+m).}
\]

Operator pełnego kroku wynosi:

\[
T=BA=\begin{pmatrix}
0&1&0&0\\
0&0&1&0\\
0&0&-1&1\\
1&1&0&0
\end{pmatrix}.
\]

Nie dodano potencjału wiążącego, tłumienia, funkcji celu, reguły wyboru fermionu, wyuczonych wag ani warunku okresu sześć. Wybrano natomiast połączenie portów i harmonogram. Ich znaczenie sprawdzono również w pełnej kontroli wariantów opisanej dalej.

To układ liniowy ze stałym operatorem. Wspólny stan wpływa na przyszłość, ale macierz nie uczy się w trakcie eksperymentu.

## 3. Ścisły świadek przejścia przez wspólny stan

Porównujemy dwa przebiegi różniące się wyłącznie prywatnym składnikiem x:

\[
s_0=(x,m,y,z),\qquad \widetilde s_0=s_0+(\varepsilon,0,0,0).
\]

Po pierwszej mikrooperacji A różnica wynosi:

\[
\widetilde s_{A}-s_A=(0,\varepsilon,0,0).
\]

**Prywatny składnik pierwszej części jest już taki sam w obu przebiegach. Cała różnica znajduje się w rejestrze m.** Prywatne składniki odbiorcy y,z jeszcze się nie zmieniły.

Po drugiej mikrooperacji B:

\[
\widetilde s_1-s_1=(0,0,0,\varepsilon).
\]

Zapis w m przechodzi do prywatnego składnika z drugiej części. Jest to mediacja dla jawnie zdefiniowanych mikrooperacji. Nie opiera się na korelacji ani na samym fakcie wspólnego odczytywania m.

### Konieczność kanału w tym modelu

W przebiegu zaburzonym po każdej operacji A zastępujemy m wartością z niezaburzonego przebiegu odniesienia w tej samej fazie. Nie ustawiamy arbitralnego zera, które zmieniłoby również normalne działanie odbiorcy. Odpowiedź prywatnych składników y,z znika dokładnie.

### Wystarczalność przeniesionego zapisu

Uruchamiamy kopię bez zaburzenia x, ale po A wstawiamy m z przebiegu zaburzonego. Prywatna trajektoria odbiorcy staje się identyczna z trajektorią zaburzoną. Jest to kontrola wystarczalności konkretnego strumienia pośredniczącego, nie dowód, że dowolna pamięć w dowolnym MRK jest wystarczająca.

### Kierunek zwrotny

Zaburzenie prywatnego y przechodzi po B do wspólnego m. Przy następnej A dociera do prywatnego x. W wybranej fazie harmonogramu odpowiedź x pojawia się po dwóch pełnych krokach, a nie po jednym. Zmiana początku obserwacji zmienia widoczne opóźnienie, dlatego zapisano obie mikrooperacje.

## 4. Wykonane interwencje

Użyto 512 losowych stanów początkowych (rozkład normalny, ziarno 260921117), 24 pełnych kroków i trzech amplitud jednostronnego zaburzenia: 10⁻⁶, 10⁻³, 0,1. Nie przygotowywano zsynchronizowanych stanów i nie filtrowano żadnej konfiguracji znakiem wymiany.

| Sprawdzian | Wynik |
|---|---:|
| Interwencje x→druga część | 1536 przypadków |
| Odpowiedź prywatnego z po jednym kroku | Δz=ε |
| Maksymalny błąd względnego wzmocnienia | 3,04·10⁻¹⁰ |
| Odtworzenie niezaburzonego m: maksymalna różnica odbiorcy | 0 |
| Przeszczepienie zaburzonego m: maksymalny błąd odtworzenia odbiorcy | 0 |
| Wyłączenie pomocniczego markera bez wpływu na dynamikę | brak zmiany |
| Interwencje y→pierwsza część | 512 przypadków |
| Odpowiedź prywatnego x po pierwszym kroku | 0 |
| Odpowiedź prywatnego x po drugim kroku | Δx=ε |
| Maksymalny błąd względnego wzmocnienia zwrotnego | 1,10·10⁻¹³ |

Każdy przypadek miał sparowane przebiegi odniesienia, zaburzenia i kontroli. Liczby w tabeli oznaczają sprawdziany programu, nie niezależne obserwacje przyrody. Symboliczne wyprowadzenie obejmuje wszystkie rzeczywiste stany i amplitudy dopuszczone przez ten model.

Dane: `causal_interventions.csv`, `reverse_interventions.csv`, `causal_summary.json` w katalogu `results`.

Niezależny skrypt `validate_exact.py`, który nie importuje implementacji kampanii numerycznej, potwierdził rachunek symboliczny. Dodatkowo przeliczył sześć kroków dla wszystkich 625 stanów z siatki {−2,−1,0,1,2}⁴. Wynik: `independent_exact_validation.json`.

### Przykład widoczny bez macierzy

Stan odniesienia:

\[
(1,1,1,3)\longmapsto(1,1,2,2).
\]

Zmiana tylko x o 0,01:

\[
(1{,}01,1,1,3)\longmapsto(1,1,2,2{,}01).
\]

Prywatny iloraz odbiorcy z/y zmienia się z 1 na 1,005. Odbiorca nie musi znać absolutnej skali nadawcy. Pełna trajektoria: `example_trajectory.csv`.

## 5. Normalizacja i kontrola pozornego sprzężenia

Interwencje przez mediator wykonywano w surowych, wspólnych jednostkach. Dopiero odczyt odnoszono do lokalnego kierunku wektora odbiorcy. Miara projektowa użyta do kontroli:

\[
d_P(u,v)=\frac1{\sqrt2}\left\|
\frac{uu^T}{u^Tu}-\frac{vv^T}{v^Tv}
\right\|_F.
\]

Jest odporna na przemnożenie każdego porównywanego niezerowego wektora przez dowolny niezerowy rzeczywisty skalar. Nie nadajemy jej automatycznie znaczenia odległości stanów kwantowych.

Wykonano 2560 kontroli skali od 10⁻⁸ do 10⁸, skalując stan oraz rozstrojenie razem. Maksymalna zmiana mierzonego efektu wyniosła 7,36·10⁻¹⁶. We wszystkich 1536 interwencjach zmienił się również kierunek prywatnego wektora odbiorcy `(y,z)`; nie była to wyłącznie zmiana wspólnej amplitudy.

Osobno porównano surową trajektorię z trajektorią normalizowaną globalnie po każdym pełnym kroku. Maksymalny błąd zgodności promieni stanu wyniósł 1,41·10⁻¹⁵, a maksymalna różnica pomiaru efektu na prywatnym odbiorcy 1,47·10⁻¹⁴. Normalizacja nie tworzy tu mechanizmu; zachowuje ten sam opis względny.

W kontroli rozdzielonych rejestrów `(x,m_A)` i `(m_B,y,z)` obie części przechodzą przez te same lokalne reguły, ale nie wymieniają wpisów. Początkowo m_A=m_B. Zaburzenie x nie zmienia odbiorcy: w 12 800 zapisanych przekrojach błąd surowy i projektowy wynosił dokładnie zero.

Jednocześnie globalne dzielenie wszystkich pięciu składników przez normę całego stanu może zmieniać same znormalizowane liczby odbiorcy nawet w tej rozłącznej kontroli. Maksymalny taki pozorny efekt w kampanii wyniósł około 0,194. Nie jest to odpowiedź odbiorcy: jego lokalne proporcje pozostają niezmienione. Dlatego nie oparto wniosku na współrzędnych ze wspólnym, zależnym od nadawcy mianownikiem.

## 6. Co stabilizuje się bez normalizacji?

Dokładny wielomian charakterystyczny T:

\[
\chi_T(\lambda)=(\lambda-1)(\lambda+1)(\lambda^2+\lambda+1).
\]

Wynikające mody mają okresy 1, 2 i 3. Cały operator spełnia:

\[
\boxed{T^6=I.}
\]

To tożsamość całkowitoliczbowa, sprawdzona symbolicznie; żadna mniejsza dodatnia potęga T nie jest I. Poszczególne szczególne stany mogą mieć krótszy okres.

Układ pozostaje ograniczony w surowych amplitudach. Między krokami zwykła norma euklidesowa może się zmieniać; nie wolno z tego wnioskować o kreacji lub utracie fizycznej energii. Istnieje dodatnio określona forma:

\[
Q=\frac16\sum_{j=0}^{5}(T^j)^TT^j,
\qquad T^TQT=Q.
\]

Wartość sᵀQs jest zachowana. Q skonstruowano diagnostycznie z T, nie zidentyfikowano go z Hamiltonianem lub fizyczną energią. Jego dodatniość jest natychmiastowa, bo suma zawiera I i pozostałe nieujemne formy kwadratowe.

**Nie występuje przyciąganie do jednej fazy:**

\[
\delta s_{n+6}=\delta s_n.
\]

Zaburzenie jest przenoszone i odzyskiwane, nie wymazywane. Ta zamknięta pętla nie zapisuje dodatkowej, kumulującej się historii kolejnych sześciokrokowych obiegów. Sam okres sześć ani ujemna wartość własna −1 nie są świadectwem fermionowej statystyki.

## 7. Czy wynik zależy od wybranego miejsca nakładania?

Nie ograniczono się do jednego dodatniego przypadku. W pamięci dwuskładnikowej można udostępnić pierwszy albo drugi składnik. W trójskładnikowej — jeden z trzech. To sześć wyborów pozycji wspólnego składnika po pominięciu samej zamiany nazw dwóch prywatnych wejść drugiej części.

Przeliczono wszystkie 12 oznakowanych rozmieszczeń i obie kolejności A→B/B→A, łącznie 24 przypadki przeciwprądu. W ośmiu zachodzi T⁶=I; odpowiadają one dwóm z sześciu wyborów pozycji. Pozostałe mają promień spektralny większy od jedności. Zmiana początku harmonogramu nie zmienia widma, ponieważ AB i BA są tutaj podobne przez odwracalny A. Nie traktujemy więc wszystkich 24 zapisów jako niezależnych odkryć.

Dla kanonicznych macierzy ograniczone warianty powstają, gdy wspólny jest drugi składnik F₂ oraz pierwszy albo trzeci składnik G₃. Udostępnienie innego portu nie daje tego samego rezultatu.

Dodatkowe 24 przypadki z F₃ zamiast F₃⁻¹ — ten sam kierunek zamiast przeciwprądu — nie dały ograniczonego pełnego operatora w tej rodzinie.

Dane: `all_port_placements.csv`, `port_summary.json`.

**Warunek „obiegi mają wspólny stan” nie wybiera sam właściwego portu.** Nie wykonano procesu uczenia, który odkrywałby ten wybór, ani nie włączono okresu sześć do kryterium generatora.

## 8. Tolerancja odziedziczonej reguły i jednostronne rozstrojenie operatora

Należy odróżnić zmianę bieżącego stanu od zmiany samej reguły transportu. Drugi test wykonano jako dodatkową, jawną rodzinę rzeczywistych współczynników — poza oryginalnym binarnym przeszukiwaniem.

Dla odziedziczonego parametru q:

\[
F_2(q)=\begin{pmatrix}0&1\\1&q\end{pmatrix},\qquad
F_3(q)=\begin{pmatrix}0&0&1\\1&0&0\\q&1&0\end{pmatrix}.
\]

Dokładnie zachowana jest wcześniejsza faktoryzacja:

\[
F_3(q)=C_3\bigl(F_2(q)\oplus1\bigr)P_{12},
\]

a więc:

\[
F_3(q)^{-1}=\begin{pmatrix}0&1&0\\0&-q&1\\1&0&0\end{pmatrix}.
\]

Jeżeli obie części korzystają z tego samego odziedziczonego parametru:

\[
T(q,q)(x,m,y,z)=(m,y,z-qy,x+qm),
\]

\[
\chi_{T(q,q)}(\lambda)=(\lambda-1)(\lambda+1)(\lambda^2+q\lambda+1).
\]

**Cały operator jest ograniczony dla −2<q<2.** Okres sześć jest szczególnym przypadkiem q=1; inne wartości mogą dawać ruch bez skończonego okresu. Wynik nie jest więc stabilnością tylko jednej izolowanej liczby.

Dowód: dla kolumn

\[
v_+=(1,1,1,q+1)^T,\quad v_-=(1,-1,1,q-1)^T,
\]
\[
u=(1,0,-1,0)^T,\quad v=(0,1,-q,-1)^T
\]

macierz S=(v_+,v_-,u,v) ma wyznacznik 2(q−2)(q+2). Dla |q|<2 jest odwracalna, a:

\[
S^{-1}T(q,q)S=\operatorname{diag}\left(1,-1,
\begin{pmatrix}0&1\\-1&-q\end{pmatrix}\right).
\]

Ostatni blok zachowuje dodatnią formę z macierzą:

\[
G(q)=\begin{pmatrix}1&q/2\\q/2&1\end{pmatrix},
\]

dodatnią właśnie dla |q|<2. Na krańcach występują nietrywialne bloki Jordana i sama obecność wartości własnych na okręgu jednostkowym już nie zapewnia ograniczoności.

Potwierdzenie numeryczne: 19 wartości q od −1,8 do 1,8, po 16 stanów, 256 kroków. Maksymalny błąd względny zachowania formy wyniósł 4,53·10⁻¹⁴.

### Co się dzieje, gdy zmieni się tylko jedna reguła?

Dopuszczając niezależny parametr r w odwrotnym generatorze:

\[
T(q,r)(x,m,y,z)=(m,y,z-ry,x+qm),
\]

\[
\chi(\lambda)=\lambda^4+r\lambda^3-q\lambda-1.
\]

Dla q≠r co najmniej jeden mod ma moduł wartości własnej większy od 1. Dowód: det T=−1; wszystkie wartości własne na okręgu jednostkowym wymagałyby rzeczywistych wartości +1 i −1. Tymczasem χ(1)=r−q i χ(−1)=q−r. Ponieważ iloczyn modułów wartości własnych wynosi 1, nie mogą też wszystkie mieć modułu nie większego niż 1, gdy choć jedna jest poza okręgiem.

Przykład q=1,01, r=1 daje promień spektralny około 1,001681986. Dla wspólnej zmiany q=r=1,01 promień wynosi 1 i nie ma narastania surowych amplitud.

Jest to ograniczenie dla pełnych amplitud, nie zakaz ograniczonego opisu projektowego. Po normalizacji jednostronnie rozstrojony układ może wybierać dominujący kierunek albo płaszczyznę. Nie jest to jednak samoczynna naprawa q−r: w badanym prawie nie ma aktualizacji parametrów, która przywracałaby ich zgodność.

**Wspólne dziedziczenie parametru pozwala zachować równowagę; nie wykazano, że niezależnie rozstrojone parametry same ponownie się uzgodnią.**

Dane: `parameter_robustness.csv`, `parameter_summary.json`, `exact.json`.

## 9. Granice odtworzenia starszych modułów

Dodatkowo odczytano historyczne archiwa wspólnego węzła, ledgera i testów przecięcia portu. W pliku `src/dual_cycle_ledger.py` z v0.22E funkcja `simulate_dual_cycle` generuje trajektorię bez odwołania do ledgera. Osobna funkcja ledgera analizuje już otrzymany przebieg. Ten konkretny zapis historii nie jest więc sprzężeniem zwrotnym do generatora. Wniosek dotyczy tej funkcji, nie wszystkich wersji Genesis.

W innych odczytanych dokumentach dodatnie przykłady portów i pasywnych ośrodków są jawnie oznaczone jako skonstruowane środowiska kontrolne. Nie wykorzystano ich deklaracji jako dowodu samorzutnego narodzenia dynamiki liczbowej.

W obecnym teście m jest aktywnym stanem: zmiana jego zawartości zmienia następne prywatne wyjście. Nie należy jednak mylić tej aktywności z uczeniem macierzy, wzrostem hierarchii ani ze zgromadzeniem całej historii w stale tym samym czterowymiarowym stanie.

## 10. Ocena pytania badawczego

| Pytanie | Odpowiedź w zakresie tego eksperymentu |
|---|---|
| Czy zaburzenie prywatnego składnika dociera do drugiej części? | Tak. |
| Czy przechodzi przez aktualizowany wspólny rejestr? | Tak: dowód mikrooperacji, cięcie i przeszczepienie zapisu. |
| Czy to tylko wspólny mianownik normalizacji? | Nie: efekt surowy i lokalny projektowy; rozłączna kontrola daje zero. |
| Czy jest odpowiedź zwrotna? | Tak, z opóźnieniem wynikającym z harmonogramu. |
| Czy cały kanoniczny układ pozostaje ograniczony? | Tak, dokładnie T⁶=I. |
| Czy zaburzenie stanu znika? | Nie: po pełnym cyklu wraca. |
| Czy każda topologia nakładania działa tak samo? | Nie. |
| Czy reguła sama odkryła topologię? | Nie badano; połączenie jest założeniem. |
| Czy model sam naprawia jednostronną zmianę operatora? | Nie w tej wersji. |
| Czy otrzymaliśmy znak fermionowy lub cząstkę? | Nie badano wymiany dwóch kompozytów ani propagacji przestrzennej. |

Najmocniejsza dozwolona teza:

> Minimalne, jawne współdzielenie rejestru przez odziedziczone operatory pamięci dwustanowej i odwróconej trójstanowej może powodować dwukierunkową odpowiedź przyczynową i ograniczony, neutralny obieg bez narzucania znaku wymiany. Automatyczny wybór tego połączenia i adaptacyjne przywracanie zgodności reguł pozostają osobnymi zadaniami.

## 11. Odtworzenie i odniesienie metodologiczne

Uruchomienie w rozpakowanym katalogu:

```bash
python -m pip install -r requirements.txt
python run_shared_response.py
python validate_exact.py
```

Pierwszy skrypt odtwarza źródłowe generatory, wykonuje sparowane interwencje, kontrole normalizacji, skan portów, testy parametrów i oryginalne testy v0.26A. Drugi niezależnie sprawdza kluczowe tożsamości symboliczne. Wyniki trafiają do `results/`.

Pliki `summary.json`, `exact.json` i `independent_exact_validation.json` zawierają wynik oraz warunki jego interpretacji. Wszystkie równości o T⁶, mediacji i rodzinie q mają wyprowadzenie dokładne; losowe próby są kontrolą implementacji, a nie substytutem dowodu.

Metodologiczny punkt odniesienia dla użycia perturbacji zamiast samej korelacji: George Stepaniants, Bingni W. Brunton, J. Nathan Kutz, *Inferring Causal Networks of Dynamical Systems through Transient Dynamics and Perturbation*, Phys. Rev. E 102, 042309 (2020), arXiv:2006.13154v2. Publikacja nie potwierdza MRK; uzasadnia ogólną wartość kontrolowanych interwencji przy badaniu sieci dynamicznych. Wyniki MRK w tym raporcie pochodzą z lokalnych źródeł, nowych jawnych założeń i przedstawionych obliczeń.
