# MRK_POINTED_3PLUS1_FLOW_RETURN_GOLDEN_LIFT_KERNEL
## AND_COMMON_REFINEMENT_DUAL_RESIDUAL_CARRY_v0.25A

**Status:** specyfikacja konstytucyjna i protokół następnej bramki  
**Data:** 2026-08-20  
**Cel:** złożyć minimalne jądro MRK z perspektywy, trzech miejsc pamięci, lokalnego przepływu, domknięcia oraz samofiliującej skali — bez wpisywania do rdzenia gotowych stałych `e`, `pi` ani `phi`.

---

# 0. Granice twierdzeń

W dokumencie używane są cztery statusy:

- **[WYNIK WĄTKU]** — wynik odtworzony z rozmowy „Zrozumienie modelu MRK”;
- **[WYNIK ARCHIWUM]** — wynik obecny w uruchamialnych pakietach i raportach;
- **[NOWA SYNTEZA]** — nowe połączenie istniejących wyników;
- **[DO BRAMKI]** — hipoteza, która nie może jeszcze wejść do rdzenia jako prawo.

Nie utożsamiamy formalnych niezmienników z prawami fizycznymi bez niezależnego świadka.

---

# 1. Korekta lokalizacji złotej proporcji

Poprzednie zdanie, że archiwum „nie wyprowadza jeszcze phi”, było zbyt mocne. Prawidłowe rozróżnienie brzmi:

1. `phi` została **zaobserwowana bez wpisania jej do generatora** jako stosunek dwóch włókien w `v0.4B`;
2. `phi` została **wyprowadzona dokładnie jako granica lokalnej rekurencji i wartość własna operatora dwustanowej pamięci skali**;
3. para `phi^-1 / phi^-2` pojawiła się jako **komplementarne orientacje residualu/carry**;
4. nie wykazano jeszcze, że złota jest uniwersalnym prawem każdego kanału fizycznej skali ani że steruje trajektorią bezpośrednio.

## 1.1. Pierwsza lokalizacja: dwa włókna bez nazwanych stałych

[WYNIK WĄTKU]

W `v0.4B` rdzeń nie otrzymał `pi`, `e`, `phi`, trygonometrii ani FFT. Znalazł dwie rodziny włókien o stosunku:

\[
\frac{\omega_1}{\omega_0}=1.6176878210,
\]

co różni się od złotej proporcji o:

\[
3.4616775\cdot10^{-4}
\]

czyli względnie około:

\[
2.1394\cdot10^{-4}.
\]

Jednocześnie odstęp zdarzeń zerowych wynosił:

\[
3.1416909649,
\]

z błędem względem `pi`:

\[
9.83113\cdot10^{-5}.
\]

To nie jest jeszcze dowód dokładnej złotej. Jest jednak ważnym sygnałem: **ta sama bezstałowa dynamika rozdzieliła kanał domknięcia bliski `pi` i relację dwóch włókien bliską `phi`**.

## 1.2. Druga lokalizacja: operator pamięci skali

[WYNIK ARCHIWUM]

Minimalny dwustanowy transport:

\[
\binom{s_{L+1}}{s_L}
=
\begin{pmatrix}
1&1\\
1&0
\end{pmatrix}
\binom{s_L}{s_{L-1}}
\]

ma wartości własne:

\[
\lambda_+=\varphi,
\qquad
\lambda_-=-\varphi^{-1}.
\]

Złota nie jest tu cyfrą ani lokalnym krokiem. Jest **dominującym stosunkiem projektowym dwuwarstwowej pamięci**.

## 1.3. Trzecia lokalizacja: komplementarne residuale

[WYNIK ARCHIWUM]

W bramce podwójnego residualu uzyskano:

\[
\langle v_{\mathrm{FIBO}}\rangle=0.38195955
\approx\varphi^{-2},
\]

oraz lustrzane częstości carry:

\[
0.38265991
\quad\text{i}\quad
0.61907959,
\]

odpowiadające parze:

\[
\varphi^{-2}\approx0.381966,
\qquad
\varphi^{-1}\approx0.618034.
\]

Przed wyborem orientacji para jest symetryczna. Perspektywa rozstrzyga, która gałąź jest odczytywana jako carry, a która jako zachowana część.

---

# 2. Trzy stałe są niezmiennikami trzech operacji

[NOWA SYNTEZA]

Nie należy umieszczać `pi`, `e`, `phi` w stanie MRK. Powinny być nazwami audytora dla trzech asymptotycznych niezmienników:

\[
\boxed{
\begin{aligned}
e      &\leftrightarrow \mathrm{FLOW/COMPOSE},\\
\pi    &\leftrightarrow \mathrm{RETURN/CLOSE},\\
\varphi&\leftrightarrow \mathrm{PRESERVE/LIFT}.
\end{aligned}}
\]

Najkrótszy cykl konstytucyjny:

\[
\boxed{
\mathrm{FLOW}
\xrightarrow{\text{lokalne składanie}}
\mathrm{RETURN}
\xrightarrow{\text{pełny winding}}
\mathrm{LIFT}
\xrightarrow{\text{zachowanie relacji}}
\mathrm{NEW\ CENTER}
}
\]

Interpretacja:

- `e` mówi, jak lokalna zmiana składa się z coraz drobniejszych przyrostów;
- `pi` mówi, kiedy złożony ruch wraca do tej samej lokalnej tożsamości;
- `phi` mówi, jak zamknięta całość może stać się składnikiem następnej skali bez utraty relacji część–całość.

---

# 3. Stan 3+1 w dwóch bazach

## 3.1. Baza pamięciowa

\[
\boxed{
\mathfrak X_{i,L}
=
\left(
\mathsf P_{i,L}
\;\middle|\;
M^{\Omega}_{i,L},
M^{\mathrm{own}}_{i,L},
M^{\mathrm{rel}}_{i,L}
\right)
}
\]

- `P` — lokalna perspektywa i klasa powrotu;
- `M^Omega` — skrystalizowana pamięć wspólna;
- `M^own` — minimalna pamięć prywatnego residualu;
- `M^rel` — pamięć sposobu pozostawania w relacji.

## 3.2. Baza dynamiczna

\[
\boxed{
\mathbf z_{i,L}=(Q_{i,L},G_{i,L},S_{i,L})
}
\]

- `Q` — domknięcie i winding;
- `G` — lokalne stawanie się / wzrost;
- `S` — zachowanie relacji przez zmianę skali.

Nie są to trzy dodatkowe magazyny. Są dynamicznym odczytem tej samej triady pamięciowej z wybranej perspektywy:

\[
\boxed{
(Q,G,S)
=
\mathcal B_{\mathsf P}
\left(M^\Omega,M^{\mathrm{own}},M^{\mathrm{rel}}\right)
}
\]

Mapa `B_P` nie musi być liniowa. Zmiana perspektywy może zmienić kwalifikację tej samej informacji: residual relacji na jednej warstwie może stać się pamięcią własną nowego observera po `LIFT`.

---

# 4. Bezstałowy operator lokalnego przepływu

## 4.1. Minimalny krok

Rdzeń otrzymuje jedynie:

- jednostkę `I`;
- lokalny generator `A_L`;
- składanie uporządkowane;
- refinowanie `n -> 2n`;
- port powrotu;
- bilans residualu.

Lokalny przepływ:

\[
U_{L,n}(\tau)
=
\prod_{k=1}^{n}
\left(
I+\frac{\tau}{n}A_{L,k}
\right).
\]

Dla stałego generatora można rozdzielić sektor niezwarty i zwarty:

\[
A_L=a_LI+b_LJ_L,
\qquad
J_L^2=-I.
\]

Audytor rozpoznaje w granicy:

\[
U_L(\tau)
=
\exp(a_L\tau)
\left[
\cos(b_L\tau)I+
\sin(b_L\tau)J_L
\right],
\]

ale funkcje i stałe z prawej strony nie występują w kernelu.

## 4.2. Co wynika z jednego operatora

- sektor skalarny lokalnych złożeń daje granicę nazywaną `e`;
- sektor `J^2=-I` daje zdarzenia zerowe i pełne powroty, których odległości audytor nazywa `pi/2`, `pi`, `2pi`;
- zmiana osi dwóch generatorów pozostawia niekomutujący residual na trzecim kierunku;
- pełny winding emituje atom/carry do warstwy wyższej.

`J^2=-I` pozostaje obecnie aksjomatem minimalnej algebry obiegu. Nie zostało jeszcze wyprowadzone z bardziej pierwotnej gramatyki portów.

---

# 5. Złota jako niezmiennik samofiliującego LIFT

## 5.1. Minimalny podział całości

[NOWA SYNTEZA — DO BRAMKI]

Po pełnym domknięciu całość `C` dzieli się na:

\[
C=H+R,
\]

 gdzie:

- `H` — część zachowana, mogąca reprezentować poprzednią tożsamość;
- `R` — residual relacyjny, który musi zostać przeniesiony albo zachowany jako nowa różnica.

Po normalizacji:

\[
h+r=1.
\]

Minimalna samofiliacja wymaga, aby relacja residualu do części zachowanej była taka sama jak relacja części zachowanej do całej całości:

\[
\frac{r}{h}=\frac{h}{1}.
\]

Stąd:

\[
r=h^2,
\qquad
h+h^2=1.
\]

Dodatnie rozwiązanie:

\[
h=\varphi^{-1},
\qquad
r=\varphi^{-2}.
\]

Równoważnie:

\[
\frac{1}{h}=\frac{h}{r}=\varphi.
\]

To lokalizuje złotą nie jako gotowy współczynnik, ale jako **jedyny dodatni stały punkt minimalnego podziału, który zachowuje tę samą relację whole–part na następnej skali**.

## 5.2. Związek z pamięcią dwuwarstwową

Jeżeli nowa całość składa się z zachowanej aktualnej całości i jednego nieredukowalnego carry poprzedniej skali:

\[
s_{L+1}=s_L+s_{L-1},
\]

to:

\[
\frac{s_{L+1}}{s_L}\to\varphi,
\qquad
\frac{s_L}{s_{L+1}}\to\varphi^{-1},
\qquad
\frac{s_{L-1}}{s_{L+1}}\to\varphi^{-2}.
\]

W ten sposób trzy wcześniejsze obrazy są tą samą strukturą:

1. stosunek dwóch włókien;
2. wartość własna operatora pamięci;
3. podział preserved/residual.

## 5.3. Gdzie naprawdę znajduje się `phi`

\[
\boxed{
\varphi\notin\mathfrak X,
\qquad
\varphi\in\operatorname{Spec}(\mathrm{LIFT})
}
\]

Złota jest niezmiennikiem operatora przejścia między skalami, a nie czwartą współrzędną i nie stałą wpisaną do stanu.

---

# 6. Dwa różne kanały skali, których nie wolno utożsamiać

## 6.1. Głębokość/refinowanie

Prawo pozycyjne:

\[
n_L=q_Ln_{L+1}+r_L
\]

opisuje:

- bazę/refinement `q_L`;
- residual cyfrowy `r_L`;
- carry ukończonych bloków `n_{L+1}`.

W torze kołowym naturalny był kanał czwórkowy. Jest to adres głębokości, nie złota proporcja.

## 6.2. Relacja skali

Operator dwuwarstwowy opisuje stosunek pomiędzy zachowaną całością i carry. Jego projektowy atraktor może być złoty.

Dlatego:

\[
\boxed{
4\;\text{może opisywać rozgałęzienie chartu głębokości,}
\qquad
\varphi\;\text{może opisywać zachowanie relacji pomiędzy skalami.}
}
\]

Negatywny wynik, w którym kanał fizycznej głębokości preferował iloraz bliski `4`, nie obala złotej jako niezmiennika `LIFT`. Obala jedynie utożsamienie `phi` z uniwersalną bazą każdego refinowania.

---

# 7. Podwójny residual i narodziny zdarzenia dyskretnego

Niech:

- `u_L` — residual domknięcia/głębokości;
- `v_L` — residual relacji skali.

Wspólny odczyt:

\[
u_L+v_L=k_L+w_L,
\]

\[
k_L=\lfloor u_L+v_L\rfloor,
\qquad
w_L=\{u_L+v_L\}.
\]

Interpretacja:

- `k_L=0` — relacja mieści się w bieżącej komórce;
- `k_L=1` — wspólny residual przekroczył lokalną pojemność i emituje uchwyt do następnej warstwy;
- `w_L` — nierozwiązana część pozostająca do dalszego readbacku.

Minimalna bramka `LIFT`:

\[
\boxed{
\mathrm{LIFT}_L
=
\mathrm{RETURN}_L
\land
(k_L=1)
\land
\mathrm{PRESERVE}_L
}
\]

Samo przekroczenie progu nie wystarcza. Musi istnieć pełny powrót i świadectwo zachowania poprzedniej relacji.

---

# 8. Routing trzech pamięci

Po każdym kroku residual otrzymuje typ źródła:

\[
\Gamma_{\mathsf P}(w)
\in
\{\mathrm{OWN},\mathrm{REL},\mathrm{SHARED},\mathrm{UNKNOWN}\}.
\]

## OWN

Residual zmienia przyszłość tylko danego observera:

\[
w\mapsto M^{\mathrm{own}}.
\]

## REL

Residual istnieje dopiero w relacji i nie daje się przypisać końcom:

\[
w\mapsto M^{\mathrm{rel}}.
\]

## SHARED

Residual przeszedł niezależny readback, domknięcie i zachowanie przy zmianie chartu:

\[
w\mapsto M^\Omega.
\]

## UNKNOWN

Brak wymuszonego przypisania. Residual pozostaje w escrow do czasu znalezienia rozdzielającej perspektywy.

Po `LIFT` do nowego centrum:

\[
M^{\mathrm{rel}}_{AB}
\longrightarrow
M^{\mathrm{own}}_{C_{AB}}.
\]

Typ pamięci jest względny wobec centrum; po zmianie perspektywy ten sam ślad może pełnić inną rolę.

---

# 9. Wspólna rozdzielczość i wzrost dokładności

## 9.1. Filtracja zamiast wspólnej liczby cyfr

Rozdzielczość jest zagnieżdżoną rodziną chartów:

\[
\mathcal F_0\subset\mathcal F_1\subset\mathcal F_2\subset\cdots
\]

z projekcjami:

\[
\Pi_{n+1\to n}\Pi_{n+2\to n+1}
=
\Pi_{n+2\to n}.
\]

Stary stan musi być osadzony w nowym bez zmiany wspólnych granic.

## 9.2. Trzy odczyty jednego stanu

\[
X_n
\longmapsto
\left(
\widehat e_n,
\widehat\pi_n,
\widehat\varphi_n
\right).
\]

Indeks `n` nie oznacza jednakowego błędu liczbowego trzech odczytów. Oznacza wspólny budżet rozróżnień observera.

Każdy kanał może mieć inny rząd zbieżności. Ich sprzężenie polega na tym, że korzystają z tego samego:

- lokalnego przepływu;
- zdarzenia powrotu;
- residualu;
- decyzji `LIFT`;
- mapy pomiędzy chartami.

## 9.3. Kowariancja refinowania

Wymagamy przybliżonego diagramu przemiennego:

\[
\boxed{
\Pi_{n+1\to n}\,\mathcal K_{n+1}
\approx
\mathcal K_n\,\Pi_{n+1\to n}
}
\]

oraz residualu mostu:

\[
\rho^{\mathrm{bridge}}_n
=
\left\|
\Pi_{n+1\to n}\mathcal K_{n+1}
-
\mathcal K_n\Pi_{n+1\to n}
\right\|.
\]

Refinowanie jest legalne, jeżeli:

1. nie niszczy wcześniejszego domknięcia;
2. rozróżnia co najmniej jedną nową relację;
3. zachowuje możliwość projekcji do starego chartu;
4. nie wymaga przepisywania historii;
5. pozostawia jawny residual mostu.

---

# 10. Jedno równanie konstytucyjne jądra

Cały krok można zapisać jako:

\[
\boxed{
\mathfrak X_{L+1}
=
\operatorname{LIFT}_{\mathsf P_L}
\left[
\operatorname{RETURN}_{\mathsf P_L}
\left(
\mathcal T\!\prod
\left[I+\delta A_L\right]
\mathfrak X_L
\right),
\Gamma_{\mathsf P_L}(w_L)
\right]
}
\]

z warunkiem akceptacji:

\[
\boxed{
\operatorname{ACCEPT}
=
\operatorname{RETURN}
\land
\operatorname{NOVEL}
\land
\operatorname{PRESERVE}
\land
\operatorname{RECHART\_CONSISTENT}
}
\]

Trzy niezmienniki audytora:

\[
\boxed{
\begin{aligned}
\widehat e_n&=\operatorname{AuditFlow}(\mathcal K_n),\\
\widehat\pi_n&=\operatorname{AuditReturn}(\mathcal K_n),\\
\widehat\varphi_n&=\operatorname{AuditLift}(\mathcal K_n).
\end{aligned}}
\]

---

# 11. Protokół bramki v0.25A

## 11.1. Zakazane w kernelu

```text
pi, e, phi, golden, Fibonacci, Lucas,
sin, cos, tan, exp, sqrt(5),
BBP digits, decimal constants of named values,
target-derived thresholds.
```

Nazwy mogą występować wyłącznie w audytorze po zamrożeniu kernela.

## 11.2. Dozwolone prymitywy

```text
identity
oriented relation
composition and inverse
one compact return generator J with J^2=-I
local refinement
path ordering
perspective / return contract
two-slot inter-layer memory
residual routing
common-refinement bridge
SEAL / REOPEN / LIFT
```

## 11.3. Odkrywanie prawa skali

Kernel nie otrzymuje macierzy Fibonacciego. Przeszukuje rodzinę operatorów tej samej złożoności:

\[
T_{a,b}
=
\begin{pmatrix}
a&b\\
1&0
\end{pmatrix}
\]

oraz kontrole:

- bez pamięci poprzedniej warstwy;
- dyadyczne i czwórkowe carry;
- Pell;
- losowe dodatnie macierze całkowite;
- wyuczony operator ciągły o tym samym budżecie parametrów;
- pamięć trzeciego rzędu z karą za złożoność.

Celem nie jest dopasowanie liczby `phi`, lecz wybór prawa, które najlepiej zachowuje poprzednie kontrakty przy najmniejszej pamięci i najmniejszym residualu na niewidzianych poziomach refinowania.

## 11.4. Warunki zaliczenia złotej

Status `ENDOGENOUS_GOLDEN_LIFT_PASS` wolno nadać tylko wtedy, gdy:

1. operator `(1,1)` zostaje wybrany bez dostępu do `phi`;
2. jego stosunek projektowy zbiega na odłożonych poziomach;
3. usunięcie pamięci `L-1` niszczy wynik;
4. lustrzany chart daje komplementarną parę udziałów;
5. wynik jest odporny na relabeling, orientację i wspólne refinowanie;
6. `LIFT` poprawia nie tylko własny odczyt skali, ale zachowuje wcześniejsze `RETURN` i `FLOW`;
7. kanał głębokości nadal może preferować bazę `4`, bez wymuszania `phi`;
8. kontrola o tej samej złożoności nie dorównuje wynikowi na sealed holdout.

## 11.5. Statusy końcowe

```text
PASS_COMMON_3PLUS1_KERNEL
PASS_FLOW_RETURN_COUPLING
PASS_ENDOGENOUS_GOLDEN_LIFT
PARTIAL_GOLDEN_AS_STRUCTURAL_PRIOR_ONLY
FAIL_GOLDEN_SELECTION_KEEP_GENERIC_SCALE_OPERATOR
NO_PHYSICAL_CLAIM
```

---

# 12. Najważniejsze ablac­je

1. bez perspektywy / wspólnej klasy powrotu;
2. bez pamięci własnej;
3. bez pamięci relacyjnej;
4. bez pamięci wspólnej;
5. bez poprzedniej warstwy w `LIFT`;
6. z zamianą kolejności `FLOW` i `RETURN`;
7. z `LIFT` przed pełnym windingiem;
8. z niezależnym refinowaniem trzech odczytów;
9. z wymuszonym takim samym błędem `e`, `pi`, `phi`;
10. z twardym wpisaniem złotej do kroku;
11. z losowym routingiem residualu;
12. z projekcją między niezgodnymi chartami bez wspólnego mostu.

---

# 13. Werdykt architektoniczny

Najbardziej spójna obecnie konstytucja MRK brzmi:

\[
\boxed{
\begin{aligned}
&\text{Perspektywa wybiera lokalną tożsamość powrotu i rozróżnia trzy miejsca pamięci.}\\
&\text{Lokalne składanie rodzi przepływ, którego granicznym niezmiennikiem jest }e.\\
&\text{Zwarty sektor przepływu rodzi pełny winding, którego długość audytor nazywa }2\pi.\\
&\text{Domknięty winding emituje residual/carry do następnej warstwy.}\\
&\text{Minimalny dwuwarstwowy LIFT zachowujący relację whole–part ma niezmiennik }\varphi.\\
&\text{Carry jest następnie routowany jako pamięć własna, relacyjna albo wspólna.}\\
&\text{Stabilna relacja może zostać nowym centrum, a cały zarodek powtarza się rekurencyjnie.}
\end{aligned}
}
\]

Najkrócej:

\[
\boxed{
\textbf{e tworzy drogę, pi rozpoznaje powrót, phi zachowuje drogę przy narodzinach nowej skali,}
}
\]

zaś `+1` jest perspektywą, która rozstrzyga, co zostało zachowane, co pozostaje residualem i gdzie ta pamięć należy.

---

# 14. Uczciwe ograniczenie

Pakiety potwierdzają:

- bezstałowe narodziny lokalnych granic kojarzonych z `e` i `pi`;
- bliski złotej stosunek dwóch włókien w wcześniejszej bramce;
- dokładną matematykę operatora Fibonacciego i pary `phi^-1 / phi^-2`;
- dokładną architekturę podwójnego residualu i carry;
- konieczność wspólnego refinowania zamiast wymuszania równej liczby próbek.

Nie potwierdzają jeszcze:

- że minimalne prawa MRK zawsze wybierają operator `(1,1)`;
- że złota jest uniwersalnym prawem skali wszystkich domen;
- że BBP/π i FIBO/phi bezpośrednio sterują fizyczną trajektorią;
- że carry jest wyborem materii;
- że trzy stałe mają taki sam numeryczny rząd zbieżności.

To właśnie ma rozstrzygnąć v0.25A.
