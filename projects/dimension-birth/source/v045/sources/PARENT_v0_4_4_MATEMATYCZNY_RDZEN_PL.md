# Matematyczny rdzeń RelationalStereoCordon v0.4.4-dev

## 1. Port nie jest tokenem

Niech `x(t)` będzie jedyną obserwowaną funkcją. Port zerowy jest akceptowany wyłącznie przy zmianie znaku:

\[
x(t_i-\epsilon)x(t_i+\epsilon)<0.
\]

Pojedynczy port nie definiuje jeszcze zamkniętego obiektu. Dwie kolejne komórki:

\[
[t_i,t_{i+1}],\qquad [t_{i+1},t_{i+2}]
\]

z portami `t_i` i `t_{i+2}` o tej samej orientacji tworzą lokalną pętlę obserwacyjną:

\[
P_i=t_{i+2}-t_i.
\]

## 2. Dwie twarze z jednej funkcji

Dla kandydata `q∈[0,1/2]` całkowite przesunięcie wynosi:

\[
\delta_i=qP_i.
\]

Budujemy symetryczne obserwacje:

\[
x_i^-(t)=x\!\left(t-\frac{\delta_i}{2}\right),
\qquad
x_i^+(t)=x\!\left(t+\frac{\delta_i}{2}\right).
\]

Dwie twarze są rozkładem parzystym i nieparzystym:

\[
H_i(t)=\frac{x_i^+(t)+x_i^-(t)}{2},
\]

\[
V_i(t)=\frac{x_i^+(t)-x_i^-(t)}{2}.
\]

To są dwie twarze **obserwacyjne**, nie dwa niezależne źródła informacji. Zamiana kanałów zachowuje `H` i zmienia znak `V`.

Dla `x(t)=sin(ωt)`:

\[
H=\sin\phi\cos\frac{ω\delta}{2},
\qquad
V=\cos\phi\sin\frac{ω\delta}{2}.
\]

Najlepsze uwarunkowanie zachodzi przy:

\[
ω\delta=\frac{\pi}{2},
\]

czyli przy `q=1/4`. Program nie zakłada tego wyniku; wybiera `q` z zamrożonej siatki.

## 3. Wybór fazy bez targetu

Dla trajektorii:

\[
\gamma_i(t)=(H_i(t),V_i(t))
\]

liczona jest bezwymiarowa miara rangi:

\[
B=\frac{4\det\Sigma}{(\operatorname{tr}\Sigma)^2}\in[0,1].
\]

`B=0` oznacza zapadnięcie do jednej osi, a `B=1` równowagę dwóch twarzy. Wynik jest mnożony przez karę za niedomknięcie i odejście od jednego windingu. Maksimum tej funkcji wybiera przesunięcie.

## 4. Domknięcie i jawny dług

Surowy residual końca pętli nie jest ukrywany:

\[
D_{close}=\frac{\|\gamma(t_{i+2})-\gamma(t_i)\|}{\sqrt{\operatorname{tr}\Sigma}}.
\]

Dopiero gdy dług leży poniżej zamrożonej granicy, jest rozprowadzany liniowo po pętli w celu obliczenia krzywizny. Wartość surowa pozostaje w certyfikacie. Duży dług daje `ROUTE`.

## 5. Krzywizna jako względny payload

Po parametryzacji długością łuku:

\[
s\in[0,L],\qquad u=s/L\in[0,1]
\]

przechowywana jest znormalizowana krzywizna:

\[
K(u)=L\kappa(Lu).
\]

`K(u)` jest niezmiennicza względem translacji, obrotu i jednolitego skalowania pętli. Długość `L` pozostaje osobnym kanałem absolutnym.

Z krzywizny odtwarzamy styczną:

\[
\theta(u)=\theta_0+\int_0^uK(v)\,dv,
\]

oraz trajektorię:

\[
\gamma(u)=\gamma_0+L\int_0^u
(\cos\theta(v),\sin\theta(v))\,dv.
\]

Dla regularnej płaskiej krzywej jest to dyskretna wersja podstawowego twierdzenia o krzywych: krzywizna wraz z długością wyznacza trajektorię do ruchu sztywnego.

## 6. Minimalna warstwa odtworzenia

Krzywizna jest rozwijana:

\[
K(u)=c_0+\sum_{k\ge1}
\left(a_k\cos2\pi ku+b_k\sin2\pi ku\right).
\]

Warstwa `m` dopuszcza:

\[
N_m=2^m
\]

punktów oraz harmoniczne do:

\[
k_{max}=2^{m-1}-1.
\]

Pierwsza warstwa spełniająca jednocześnie zamrożone warunki:

```text
błąd stycznych ≤ 0.055
błąd trajektorii ≤ 0.030
błąd domknięcia ≤ 0.050
```

jest `m*`.

`m*` nie jest uniwersalną stałą fizyczną. Jest minimalną warstwą odczytu dla konkretnej tolerancji i aktualnego dekodera.

## 7. Kanał absolutny i relatywny

Certyfikat rozdziela:

```text
RELATIVE
K(u), winding, m*, słowo wykonawcze

ABSOLUTE
L, działanie, okres P, gęstość N/L
```

Testy wykazały:

```text
amplituda ×3.7  → L ×3.7, K(u) bez zmiany
częstotliwość ×2.5 → P /2.5, L i K(u) bez zmiany
```

## 8. Czwórkowy szkielet wykonawczy

Po integracji krzywizny kierunek stycznej jest dzielony na cztery sektory:

```text
A = +H
C = +V
T = −H
G = −V
```

Litera zachowuje sektor, a dokładny residual fazowy `ρ_j∈[-π/4,π/4]` zachowuje położenie wewnątrz sektora:

\[
\theta_j=\theta_{q_j}+\rho_j.
\]

Same litery nie wystarczają do bezstratnego odczytu. Właściwym obiektem jest:

\[
(L,m^*,q_0\ldots q_{N-1},\rho_0\ldots\rho_{N-1},\Gamma_{close}).
\]

## 9. Druga nić

Komplement:

```text
A↔T
C↔G
```

Nić przeciwna jest reverse-complementem. Residuale są odwracane w kolejności; nie stanowią drugiego niezależnego payloadu. Odczyt obu nici musi dać tę samą pętlę w przeciwnych orientacjach.

Uszkodzenie jednego symbolu w witnessie dało względny dług trajektorii:

```text
0.7653668647
```

## 10. Granica claimu

Konstrukcja dowodzi jedynie, że na badanych funkcjach syntetycznych można uzyskać stabilny, samoodtwarzający opis pętli. Nie dowodzi biologicznego DNA, mechaniki kwantowej, RH ani modelu klinicznego.
