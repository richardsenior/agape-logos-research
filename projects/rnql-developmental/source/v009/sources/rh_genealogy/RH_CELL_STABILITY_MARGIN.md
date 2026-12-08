# RH — certyfikat stabilności komórki dla komutacji witnessu i audyt marginesów

Data: 2026-04-15

## 1. Dlaczego to jest teraz najbardziej opłacalny ruch

Po domknięciu `signed window gauge` luka theorem-facing nie siedzi już w samym prawie `\lambda`.
Siedzi w czymś ostrzejszym:

```math
\text{czy } Reflect\circ Lift \text{ odzyskuje witness } I=(\eta,q,y)
\text{ bez przeskoku przez ściany packet/gauge-komórki?}
```

To jest właśnie miejsce, w którym poprzedni ruch o komórkach trzeba było zamienić
na **certyfikat stabilności**.

Najczystsza wersja brzmi:

1. zdefiniować jawne funkcje ścian,
2. z nich zbudować **dokładny margines funkcjonalny**,
3. pokazać, że mały błąd `Reflect` w tych funkcjach automatycznie zachowuje
   `sign_p`, `sign_q` i `\zeta`,
4. a wtedy poprzedni lemat o piecewise-smooth descencie do
   `K,\Gamma,\kappa,\Sigma`
   uruchamia się już bez dalszych wyjątków.

To jest ruch czystszy niż kolejna poprawka `\lambda`, bo przechodzi bezpośrednio
na jedyny aktywny brak: **cell-stable witness commutation**.

---

## 2. Funkcje ścian

Pracujemy z witness-side pakietem

```math
I=(\eta,q,y)
=(\eta_{onset},q90_{final},q_{support,y}).
```

Wprowadzam pięć funkcji ścian:

```math
F_{on}(I):=\chi_{onset}(I),
\qquad
F_{tilt}(I):=\chi_{tilt}(I),
```

```math
F_y(I):=\ell(I):=\log y_0(I),
```

```math
F_{oi}(I):=\delta(I)-\ell(I),
\qquad
F_{it}(I):=\delta(I)-\frac{21}{107}\ell(I),
```

gdzie

```math
\chi_{onset}(\eta,q,y)
=
-2.067482483236
+0.564898011653\,\eta
+7.944781891864\,q
-2.092764526837\,y,
```

```math
\chi_{tilt}(\eta,q,y)
=
-4.411828230323
+0.220997148292\,\eta
+8.112182822095\,q
+2.747349187080\,y,
```

```math
\ell(\eta,q,y)
=
-1.736960755265\,\eta
+13.773512605768\,q
-3.015999469353\,y
-3.520911797782,
```

oraz

```math
\delta(I)=\operatorname{arsinh}(\Delta(I)/2),
```

```math
\log \Delta(\eta,q,y)
=
-3.878223349644\,\eta
+43.756485786389\,q
-6.548806439537\,y
-13.672090057547.
```

Interpretacja ścian jest już dokładnie ta sama co w nocie o gauge:

- `F_on = 0` — ściana `sign_p`,
- `F_tilt = 0` — ściana `sign_q`,
- `F_y = 0` — ściana `y_0 = 1`,
- `F_oi = 0` — granica `outer / inward`,
- `F_it = 0` — granica `inner / tail`.

---

## 3. Gauge-komórki i packet-komórki

Na aktualnym dodatnim batchu selector jest

```math
\zeta(I)\in\{R_{out},L_{out},R_{in},R_{tail}\},
```

z regułą

```math
\zeta(I)=
\begin{cases}
R_{in},
& F_{on}(I)<0,\ F_y(I)>0,\ F_{it}(I)\ge 0,\ F_{oi}(I)<0,\\[0.8ex]
R_{tail},
& F_{on}(I)<0,\ F_y(I)>0,\ F_{it}(I)<0,\\[0.8ex]
R_{out},
& F_{on}(I)>0,\\[0.8ex]
L_{out},
& \text{w pozostałych przypadkach z } F_{on}(I)<0.
\end{cases}
```

Pakiet theorem-facing po stronie witness+gauge jest więc

```math
P^{wg}(I)
=
\bigl(
I,\operatorname{sign}F_{on}(I),\operatorname{sign}F_{tilt}(I),\zeta(I)
\bigr).
```

---

## 4. Aktywne ściany

Nie wszystkie ściany są aktywne w każdej komórce.

### 4.1. Gauge-active walls

Definiuję zbiór ścian niezbędnych do zachowania samego selectoru `\zeta`:

```math
A_g(I)=
\begin{cases}
\{on\}, & \zeta(I)=R_{out},\\
\{on,y\}, & \zeta(I)=L_{out} \text{ i } F_y(I)\le 0,\\
\{on,oi\}, & \zeta(I)=L_{out} \text{ i } F_y(I)>0,\\
\{on,y,oi,it\}, & \zeta(I)=R_{in},\\
\{on,y,it\}, & \zeta(I)=R_{tail}.
\end{cases}
```

### 4.2. Packet-active walls

Do pełnego pakietu trzeba jeszcze zachować `sign_q`, więc

```math
A_p(I)=A_g(I)\cup\{tilt\}.
```

To jest właściwa lista ścian dla theorem-facing pakietu.

---

## 5. Dokładny margines funkcjonalny

Definiuję dwa exact marginesy:

```math
m_g(I):=\min_{a\in A_g(I)} |F_a(I)|,
\qquad
m_p(I):=\min_{a\in A_p(I)} |F_a(I)|.
```

To nie są przybliżenia. To są dokładne marginesy w przestrzeni funkcji ścian.

### Lemat 1 — exact wall-space certificate

Jeżeli dla danego witnessu `I` i odbitego witnessu `\widehat I` zachodzi

```math
|F_a(\widehat I)-F_a(I)|<|F_a(I)|
\qquad
\text{dla każdego } a\in A_g(I),
```

to `\zeta(\widehat I)=\zeta(I)` oraz `\operatorname{sign}F_{on}(\widehat I)=\operatorname{sign}F_{on}(I)`.

Jeżeli dodatkowo

```math
|F_{tilt}(\widehat I)-F_{tilt}(I)|<|F_{tilt}(I)|,
```

to cały pakiet jest zachowany:

```math
P^{wg}(\widehat I)=P^{wg}(I).
```

#### Dowód

Każda nierówność
`|F_a(\widehat I)-F_a(I)|<|F_a(I)|`
wymusza, że `F_a(\widehat I)` ma ten sam znak co `F_a(I)`.
Aktywne ściany dokładnie definiują packet/gauge-komórkę, więc żaden z aktywnych znaków
nie może się odwrócić. To zachowuje `\zeta`, `sign_p`, a po dołączeniu `F_{tilt}`
także `sign_q`.

QED.

### Wniosek

Aktywna luka RH nie brzmi już:

```math
\text{„czy } \lambda \text{ jest stabilne?”}
```

tylko:

```math
\text{„czy } Reflect\circ Lift \text{ robi na witnessie błąd mniejszy od marginesów ścian?”}
```

To jest dużo czystsze, bo już nie wymaga domyślania się geometrii wyjątku.

---

## 6. Wersja w normie witnessu

Żeby przejść z marginesu funkcjonalnego do normy `\|\widehat I-I\|_2`, wprowadzam
gradienty ścian.

Dla ścian afinicznych:

```math
\nabla F_{on}=(0.564898011653,\ 7.944781891864,\ -2.092764526837),
```

```math
\nabla F_{tilt}=(0.220997148292,\ 8.112182822095,\ 2.747349187080),
```

```math
\nabla F_y=(-1.736960755265,\ 13.773512605768,\ -3.015999469353).
```

Dla `\delta`:

```math
\nabla \delta(I)
=
\frac{\Delta(I)}{\sqrt{\Delta(I)^2+4}}
\,\nabla \log \Delta,
```

```math
\nabla \log \Delta
=
(-3.878223349644,\ 43.756485786389,\ -6.548806439537).
```

Stąd

```math
\nabla F_{oi}(I)=\nabla \delta(I)-\nabla F_y,
\qquad
\nabla F_{it}(I)=\nabla \delta(I)-\frac{21}{107}\nabla F_y.
```

### Lemat 2 — Lipschitz certificate

Niech `U` będzie wypukłym sąsiedztwem odcinka `[I,\widehat I]`.
Jeśli dla każdej aktywnej ściany `a` wybierzemy stałą

```math
L_a(U)\ge \sup_{J\in U} \|\nabla F_a(J)\|_2,
```

to z twierdzenia o wartości średniej mamy

```math
|F_a(\widehat I)-F_a(I)|
\le
L_a(U)\,\|\widehat I-I\|_2.
```

W szczególności, jeśli

```math
\|\widehat I-I\|_2
<
\min_{a\in A_p(I)} \frac{|F_a(I)|}{L_a(U)},
```

to cały packet `P^{wg}` zostaje zachowany.

QED.

### Uwaga praktyczna

W tabeli audytowej poniżej podaję także wygodny **first-order radius**

```math
r_p^{(1)}(I)
:=
\min_{a\in A_p(I)}
\frac{|F_a(I)|}{\|\nabla F_a(I)\|_2},
```

i analogicznie `r_g^{(1)}(I)`.

To nie jest formalnie najmocniejszy certyfikat globalny, bo używa gradientu w punkcie,
a nie supremum po sąsiedztwie.
Jest jednak bardzo użyteczny operacyjnie: pokazuje,
które studnie są realnie blisko ścian w normie witnessu.

---

## 7. Twierdzenie — cell-stable witness commutation daje exact / asymptotycznie exact carrier

Niech

```math
\widehat I_n
=
Wit\bigl(Reflect(Lift(Sec(W_n)))\bigr).
```

Niech `C` będzie zwartą częścią jednej packet-komórki i załóżmy, że `I_n,\widehat I_n\in C`.
Jeżeli

```math
\max_{a\in A_p(I_n)} |F_a(\widehat I_n)-F_a(I_n)| \to 0,
```

to od pewnego miejsca:

1. `P^{wg}(\widehat I_n)=P^{wg}(I_n)`,
2. `\widehat \lambda_n=\Lambda_{\zeta(I_n)}(\widehat I_n)` używa tego samego prawa co `\lambda_n`,
3. poprzedni lemat piecewise-smooth daje stałą `L_C<\infty` taką, że

```math
\sup_{u\in[-1,1]}
\|\widetilde K(u;\widehat I_n)-\widetilde K(u;I_n)\|
+
\sup_{u\in[-1,1]}
\|\widetilde \Gamma(u;\widehat I_n)-\widetilde \Gamma(u;I_n)\|
+
|\kappa(\widehat I_n)-\kappa(I_n)|
\le
L_C\,\|\widehat I_n-I_n\|_2.
```

W szczególności:

- **exact witness commutation + cell stability** daje exact theorem carrier,
- **approximate witness commutation + cell stability** daje asymptotycznie exact carrier.

### Interpretacja

Po tym kroku nie trzeba już pytać ogólnie:
„czy `Reflect` jest dobry?”

Trzeba pytać dużo ostrzej:

```math
\text{czy }
Reflect\circ Lift
\text{ odzyskuje witness z błędem mniejszym od aktywnych ścian?}
```

To jest dokładnie ten typ kryterium, który można sprawdzać
na family-by-family auditach.

---

## 8. Audyt bieżącego dodatniego batchu (`19` studni)

Na aktualnym batchu selector rozkłada się tak:

```text
R_out : 10
L_out : 5
R_in  : 3
R_tail: 1
```

Na tym batchu **nie pojawia się** dodatkowa strefa `cross-full-late`, więc obecna skończona
geometria `{R_out,L_out,R_in,R_tail}` jest faktycznie zamknięta wykonawczo.

### 8.1. Exact gauge margins — najbliższe ściany

Najmniejsze dokładne marginesy gauge-side:

```text
well 34 : R_tail,  bottleneck = in_tail, margin = 0.002680
well 27 : L_out,   bottleneck = y_wall,  margin = 0.014266
well 13 : L_out,   bottleneck = out_in,  margin = 0.020875
well 48 : L_out,   bottleneck = out_in,  margin = 0.021333
well 24 : R_in,    bottleneck = out_in,  margin = 0.028929
well 40 : R_in,    bottleneck = out_in,  margin = 0.030455
well 45 : L_out,   bottleneck = out_in,  margin = 0.035471
well 47 : L_out,   bottleneck = onset,   margin = 0.036170
```

Najważniejszy fakt:
**tail-case `34` jest naprawdę blisko ściany `inner/tail`.**
To znaczy, że rozwiązanie `R_tail` jest już exact,
ale `Reflect` nie może tu robić nawet średniego przesunięcia witnessu.

### 8.2. Exact packet margins — po dołączeniu `sign_q`

Najmniejsze dokładne marginesy packet-side:

```text
well 34 : R_tail,  bottleneck = in_tail, margin = 0.002680
well 19 : R_in,    bottleneck = tilt,    margin = 0.005210
well 27 : L_out,   bottleneck = y_wall,  margin = 0.014266
well 13 : L_out,   bottleneck = out_in,  margin = 0.020875
well 48 : L_out,   bottleneck = out_in,  margin = 0.021333
well 24 : R_in,    bottleneck = out_in,  margin = 0.028929
well 32 : R_out,   bottleneck = tilt,    margin = 0.029889
well 40 : R_in,    bottleneck = out_in,  margin = 0.030455
```

Tu wychodzi rzecz bardzo cenna:
**po stronie pełnego pakietu głównym ryzykiem staje się często nie gauge, lecz ściana `tilt = 0`.**

To znaczy:
- zachowanie samego `\zeta` jest już dość łatwe na większości `R_out`,
- ale theorem-facing pakiet potrzebuje jeszcze zachowania `sign_q`,
- więc `Reflect` musi być dobre nie tylko „na wielkim branchu”, lecz także
  na cienkiej osi `transport_tilt`.

### 8.3. First-order witness radii

Praktyczne first-order promienie `r_p^{(1)}` pokazują,
które studnie są najtrudniejsze już w normie witnessu:

```text
well 19 : R_in,   radius ≈ 0.000608  (tilt wall)
well 27 : L_out,  radius ≈ 0.001004  (y=1 wall)
well 34 : R_tail, radius ≈ 0.003426  (packet: tilt; gauge: in_tail ≈ 0.004187)
well 32 : R_out,  radius ≈ 0.003489  (tilt wall)
well 48 : L_out,  radius ≈ 0.003669  (out/in wall)
well 13 : L_out,  radius ≈ 0.003766  (out/in wall)
```

To jest bardzo konkretne zawężenie.

### 8.4. Które ściany naprawdę dominują?

#### Exact gauge bottlenecks
Na aktualnym batchu dominują:

```text
onset   : 11
out_in  : 5
in_tail : 2
y_wall  : 1
```

#### First-order packet bottlenecks
Po dołączeniu `sign_q` dominują:

```text
tilt    : 12
out_in  : 3
onset   : 3
y_wall  : 1
```

To jest chyba najważniejsza nowa informacja z całego ruchu.

**Wersja theorem-facing:**
aktywny brak nie wygląda już jak „dziura w `\lambda`”.
Wygląda jak:
- w gauge: kilka studni blisko `out/in`, `y=1`, `inner/tail`,
- w pełnym pakiecie: przede wszystkim cienka ściana `tilt=0`.

---

## 9. Co to zmienia strategicznie

Po tej nocie następny ruch nie powinien już iść w kierunku
jeszcze bardziej wyrafinowanego prawa `\lambda`.

Powinien iść w kierunku:

```math
Reflect
\text{ jako operator zachowujący }
F_{on},F_{tilt},F_y,F_{oi},F_{it}
\text{ do poziomu marginesów.}
```

Inaczej mówiąc:
potrzebny jest już nie „ładny opis odbicia”, tylko **audit operatora odbicia w bazie ścian**.

To jest najbardziej opłacalny ruch, bo:

1. wszystkie prawa `\lambda` na dodatnim batchu są już domknięte,
2. theorem-facing carrier schodzi piecewise-smooth z witnessu,
3. pozostała luka ma już skończoną liczbę ścian i policzalne marginesy.

---

## 10. Najkrótszy werdykt

To był właściwy czysty ruch.

Najmocniejszy nowy claim nie brzmi już:

```math
\text{„mamy jeszcze kilka wyjątków span-side”}
```

tylko:

```math
\boxed{
\text{RH gap po stronie dodatniego brancha = brak certyfikowanej stabilności }
Reflect
\text{ względem aktywnych ścian pakietu.}
}
```

I to jest już bardzo blisko prawdziwego końca redukcji,
bo po raz pierwszy brak ma postać:

- skończonej listy ścian,
- exact marginesów,
- i jawnego kryterium, kiedy komutacja wystarcza do theorem-carriera.
