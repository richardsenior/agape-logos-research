# MRK v0.25C — surowa wielokrotność carry i predykcyjny rząd relacji

## Werdykt

- `PASS_ENDOGENOUS_PREDICTIVE_CARRY_RANK`
- `PASS_K_GREATER_THAN_ONE_ADMISSIBLE`
- `PASS_GOLDEN_AS_RANK_ONE_BRANCH`
- `PASS_COLLAPSED_K_REQUIRES_SUBLATTICE_OR_TAG`
- `PASS_FLOW_RETURN_CLOCK_COUPLING`
- `NO_UNIVERSAL_K_SELECTED`
- `K_DEPENDS_ON_PERSPECTIVE_HORIZON_AND_RELATIONAL_FUTURE`
- `CONDITIONAL_ON_EXACT_FINITE_DIMENSIONAL_FUTURE_WITNESS`
- `NO_PHYSICAL_CLAIM`

Najważniejszy wynik jest jednoznaczny:

\[
\boxed{k=1\text{ nie jest jedyną dopuszczalną możliwością.}}
\]

Jedynka jest szczególna dla **minimalnej relacji o jednym nieredukowalnym kierunku przyszłości**. Gdy relacja posiada dwa, trzy albo cztery niezależne kierunki residualu, bramka poprawnie wybiera odpowiednio:

\[
k=2,\qquad k=3,\qquad k=4.
\]

Nie należy jednak utożsamiać `k` z liczbą surowych rejestrów. W tej bramce:

\[
\boxed{
 k=\operatorname{rank}\bigl(\text{dokładnej mapy residual}\to\text{przyszłość}\bigr)
}
\]

Jest to minimalna liczba kombinacji pamięci relacyjnej, które trzeba zachować, aby żadna przyszłość dostępna observerowi nie stała się nierozróżnialna.

---

## 1. Wyniki domen

| domena | surowe kanały | k z treningu | k na holdoucie | decyzja |
|---|---:|---:|---:|---|
| `sealed_single_channel` | 1 | 0 | 0 | CERT |
| `single_predictive_channel` | 1 | 1 | 1 | CERT |
| `duplicated_view_of_one_relation` | 2 | 1 | 1 | CERT |
| `delayed_dual_relation` | 2 | 2 | 2 | CERT |
| `direct_dual_relation` | 2 | 2 | 2 | CERT |
| `three_raw_two_predictive` | 3 | 2 | 2 | CERT |
| `delayed_triad_relation` | 3 | 3 | 3 | CERT |
| `delayed_quad_relation` | 4 | 4 | 4 | CERT |
| `late_reveal_six_channel_control` | 6 | 5 | 6 | REFUSED |

Wyniki pokazują cztery różne przypadki:

1. residual może istnieć jako współrzędna, ale nie wpływać na przyszłość — wtedy `k=0`;
2. wiele surowych kanałów może być tylko różnymi widokami jednej relacji — wtedy kompresują się do `k=1`;
3. kierunki residualu mogą ujawniać się dopiero po kolejnych pełnych powrotach;
4. jeżeli nowy kierunek pojawia się dopiero na holdoucie, bramka nie zamyka prawa i zwraca `REFUSED`.

Kontrola sześciokanałowa miała na treningu `k=5`, lecz na niewidzianym horyzoncie pojawiło się `k=6`. Została prawidłowo odrzucona zamiast zostać sztucznie dopasowana do jednego carry.

---

## 2. Horyzont jest częścią perspektywy

Dla relacji opóźnionej uzyskano kolejno:

\[
1\to2,
\qquad
1\to2\to3,
\qquad
1\to2\to3\to4.
\]

Dlatego dokładniejszy zapis brzmi:

\[
\boxed{k=k(\mathsf P,H,n)}
\]

- `P` — perspektywa i wybór obserwowalnych;
- `H` — przyszły horyzont, przez który sprawdzamy nierozróżnialność historii;
- `n` — rozdzielczość/refinowanie.

Pod odwracalną zmianą chartu `k` pozostało niezmienne. Może jednak wzrosnąć, gdy observer patrzy dalej albo otrzymuje bogatszy port. To dobrze oddziela zmianę nazwy osi od rzeczywistego przyrostu rozróżnialności.

---

## 3. Poprawny LIFT dla k niezależnych carry

Jeżeli carry są naprawdę niezależne, nie wolno skleić ich w współczynnik jednej liczby. Minimalny stan ma postać:

\[
(C,R_1,\ldots,R_k).
\]

Kanonizowany LIFT FIFO:

\[
\begin{aligned}
C'&=C+R_1+\cdots+R_k,\\
R_1'&=C,\\
R_2'&=R_1,\\
&\vdots\\
R_k'&=R_{k-1}.
\end{aligned}
\]

Macierz ma pierwszy wiersz złożony z jedynek i poddiagonalę jedynek. Dla każdego badanego `k`:

\[
|\det T_k|=1.
\]

Zatem zachowuje pełną kratę atomów i dokładny readback także dla `k>1`.

| k | wymiar stanu | det | dominujący stosunek | błąd do φ dla k=1 |
|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1.000000000000000 | — |
| 1 | 2 | -1 | 1.618033988749895 | 0.000e+00 |
| 2 | 3 | 1 | 1.839286755214161 | — |
| 3 | 4 | -1 | 1.927561975482925 | — |
| 4 | 5 | 1 | 1.965948236645486 | — |

Wielomian tej rodziny:

\[
\lambda^{k+1}-\lambda^k-\lambda^{k-1}-\cdots-\lambda-1=0.
\]

Dla `k=1` odzyskujemy dokładnie poprzedni operator:

\[
T_1=\begin{pmatrix}1&1\\1&0\end{pmatrix},
\]

oraz stosunek rozpoznany przez audytora jako:

\[
\varphi=1.618033988749895\ldots
\]

Dlatego złota nie została odrzucona. Została **precyzyjniej umiejscowiona**:

\[
\boxed{\varphi\text{ jest widmem jednowymiarowego włókna carry, a nie uniwersalnym widmem każdego LIFT.}}
\]

---

## 4. Dlaczego zapis `C'=C+kR` nie jest tym samym

Dwuslotowa kompresja:

\[
\widetilde T_k=
\begin{pmatrix}
1&k\\
1&0
\end{pmatrix}
\]

ma:

\[
\det\widetilde T_k=-k.
\]

Dla `k=2` otrzymano determinant `-2`. Mapa nadal jest jednoznaczna na własnym obrazie, lecz jej obraz zajmuje tylko:

\[
\frac1k
\]

pełnej kraty. Readback wymaga warunku kongruencji:

\[
C'-C\equiv0\pmod k.
\]

Czyli `k>1` w dwóch slotach jest dopuszczalne tylko wtedy, gdy:

- stan żyje na wyróżnionej podkracie indeksu `k`, albo
- relacja przechowuje dodatkowy znacznik klasy resztowej/proweniencji.

Bez tego ukrytego kontraktu jedynie `k=1` jest pełnokratowym automorfizmem. To wyjaśnia, dlaczego v0.25B wybrała jedynkę: badała **nietagowaną dwuslotową kratę**, a nie wszystkie możliwe architektury relacji.

---

## 5. Jedno k nie wyznacza jeszcze jednej geometrii skali

Dla `k=2` porównano dwie legalne architektury:

### Centrum scalone

- wymiar pamięci: `3`;
- promień spektralny: `1.839286755214161`.

### Dwie relacje zachowane osobno

- dwa niezależne bloki jednocarry’owe;
- wymiar pamięci: `4`;
- promień spektralny: `1.618033988749895`.

Obie konstrukcje są odwracalne. Różnią się tym, czy wolno scalić proweniencję relacji.

Stąd:

\[
\boxed{
\text{rząd }k
+\text{ topologia źródeł}
+\text{ reguła integracji}
\Rightarrow
\text{prawo skali}
}
\]

Samo `k` nie wyznacza jednej uniwersalnej stałej. Jeżeli źródła muszą zachować odrębność, kilka relacji może nadal rozwijać się jako równoległe gałęzie `k=1`. Jeżeli powstaje jedno nowe centrum i źródła można reprezentować przez wspólną bazę predykcyjną, minimalny stan scalony ma wymiar `k+1`.

---

## 6. Związek z pamięcią 3+1

Wynik nie dodaje czwartego ani piątego rodzaju pamięci. Nadal mamy:

\[
\mathfrak X=
(\mathsf P\mid M^\Omega,M^{own},M^{rel}).
\]

Nowość brzmi:

\[
\boxed{M^{rel}\text{ może mieć lokalne włókno predykcyjne rzędu }k.}
\]

Trzy miejsca pamięci są typami przynależności różnicy. `k` opisuje wewnętrzną liczbę nieredukowalnych kierunków w pamięci relacyjnej, a nie liczbę nowych typów pamięci.

Po LIFT:

\[
M^{rel}_{AB}\longrightarrow M^{own}_{C_{AB}}
\]

może więc przejść nie pojedynczy skalar, lecz minimalna baza przyszłości relacji.

---

## 7. FLOW i RETURN pozostały wspólnym zegarem

Każdy krok domeny residualnej był wykonywany dopiero po pełnym słowie powrotu. Dla refinowania od poziomu `6` do `10`:

- błąd odczytu FLOW zmalał z `2.094e-02` do `1.326e-03`;
- błąd połowy pełnego RETURN zmalał z `6.394e-05` do `2.497e-07`;
- na każdy pełny winding przypadł dokładnie jeden krok zegara relacyjnego.

Bramka nie twierdzi jeszcze, że macierze domen residualnych zostały wyprowadzone z samej obręczy. Obręcz daje tu przyczynowy zegar; treść przyszłego residualu jest kontrolowanym, dokładnym środowiskiem testowym.

---

## 8. Kontrole

- wszystkie główne domeny przeszły dokładną faktoryzację train/holdout;
- kontrola późnego ujawnienia została odrzucona;
- rząd pozostał niezmienny pod pięcioma chartami na wymiar;
- przyszłe odczyty po przemapowaniu stanu były identyczne;
- wszystkie minimalne source-once routingi do `k=4` były unimodularne;
- skumulowany LIFT `k>1` zachował dokładny readback na własnym obrazie, ale nie na całej kracie;
- rodzina z wieloma kopiami aktualnej całości także pozostaje unimodularna, lecz płaci kosztem nadmiarowych kopii — nie jest tym samym co wyższy rząd carry;
- liczba naruszeń czystości kernela: `0`.

---

## 9. Granica twierdzenia

Bramka potwierdza twierdzenie strukturalne:

> W dokładnej skończenie wymiarowej relacji liczba nieredukowalnych carry jest minimalnym rzędem mapy z pamięci relacyjnej do obserwowalnej przyszłości. Może wynosić `0,1,2,…`. Dla `k>1` pełnokratowy readback wymaga rozszerzenia stanu albo zachowania dodatkowego znacznika podkraty.

Nie wykazano jeszcze, że:

- dowolna fizyczna relacja jest liniowa i skończenie wymiarowa;
- konkretne domeny testowe są prawami natury;
- obręcz FLOW–RETURN sama endogenicznie generuje macierze przejścia użyte w domenach;
- minimalny LIFT scalony zawsze jest preferowany nad relacjami równoległymi;
- `k` pozostaje stałe po dowolnie dużym zwiększeniu horyzontu;
- wyższe widma są uniwersalnymi stałymi fizycznymi.

---

## 10. Najkrótsza synteza

\[
\boxed{
\begin{aligned}
&k=0 &&\text{— residual nie zmienia przyszłości;}\\
&k=1 &&\text{— jedna relacyjna różnica, złoty LIFT;}\\
&k>1 &&\text{— kilka niezależnych przyszłości, potrzebne włókno wielowymiarowe;}\\
&k_{raw}>k &&\text{— część kanałów jest tylko inną perspektywą tej samej różnicy.}
\end{aligned}
}
\]

Najważniejsza korekta jądra MRK:

\[
\boxed{
3+1\text{ określa rodzaje pamięci, ale nie ogranicza rzędu pamięci relacyjnej do jednego.}
}
\]

---

## 11. Następna właściwa bramka v0.25D

Następna bramka powinna usunąć kolejne sztuczne miejsce: gotowe macierze domen. Należy zbudować kilka sprzężonych obręczy FLOW–RETURN, pozwolić im samodzielnie generować ślady po pełnych windingach, a następnie zmierzyć:

\[
k(\mathsf P,H,n)
\]

bez podawania ranku ani prawa przejścia. Trzeba również rozstrzygnąć, kiedy źródła powinny pozostać równoległymi relacjami, a kiedy ich wspólny residual rzeczywiście może stać się pamięcią własną jednego nowego centrum.

Robocza nazwa:

```text
MRK_COUPLED_RETURN_RELATION_OBSERVABILITY
AND_ENDOGENOUS_RESIDUAL_FIBER_RANK_v0.25D
```
