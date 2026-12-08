# Matematyczny rdzeń v0.4.5-dev

## 1. Bazowa komórka pozioma

Nośnik skalarny `x₀(t)` dostarcza poprzecznych portów zerowych. Porty o tej samej orientacji wyznaczają lokalne cykle:

\[
W_i=[z_i,z_{i+2}].
\]

Dokładny rodzic v0.4.4 buduje z każdego cyklu dwie przesunięte twarze, zamkniętą trajektorię stereoskopową i profil stycznej/krzywizny. Dla każdej obserwacji powstaje descriptor. Przy wielu obserwacjach descriptory są konkatenowane, lecz wszystkie pozostają związane z tą samą bazą portów nośnika.

Descriptor komórki ma postać:

\[
p_i\in\mathbb R^d.
\]

Zawiera znormalizowany profil trajektorii oraz małą, jawnie ważoną warstwę wielkości absolutnych: obwód, promień RMS, dług domknięcia, równowagę twarzy i winding.

## 2. Discovery i residual

Pierwsza część uporządkowanych komórek jest discovery. Wyłącznie na niej wybierane są:

- przesunięcie stereoskopowe;
- średnia rodziny;
- częstości kolejnych kandydatów.

Szablon rodziny:

\[
\bar p=\frac{1}{N_D}\sum_{i<N_D}p_i.
\]

Residual:

\[
r_i=p_i-\bar p.
\]

Residual nie jest automatycznie błędem do wyzerowania. Jest kandydatem na nową relację pionową pomiędzy kolejnymi komórkami poziomymi.

## 3. Minimalny kordon pionowy

Dla częstości `f` mierzonej w cyklach na komórkę model dopasowuje na discovery:

\[
r_i\approx A\cos(2\pi fi)+B\sin(2\pi fi),
\]

przy czym `A,B∈R^d` są dwiema twarzami zmiany kształtu rodziny.

Jeżeli `A` i `B` są liniowo niezależne, residual bezpośrednio tworzy trajektorię:

\[
q_i=(c_i,s_i).
\]

Jeżeli jedna twarz zapada się, program może wykonać minimalne dopełnienie opóźnieniowe o ćwierć lokalnego okresu. Ten tryb ma ostrzejszą bramkę równowagi i nadal musi przejść holdout, nulle oraz transport.

## 4. Testy naturalności

Kandydat staje się legalnym kordonem pionowym dopiero po przejściu wszystkich warunków.

### Transfer holdout

Parametry `f,A,B` są zamrażane po discovery. Na późniejszych komórkach mierzymy wyjaśnioną energię bez refitu.

### Null niszczący kolejność

Wiersze residualu są deterministycznie permutowane. Kandydat musi osiągnąć na holdoucie wynik wyższy niż najlepszy z nulli o zamrożony margines. Test pyta, czy istnieje trajektoria, a nie tylko często występujący zbiór kształtów.

### Transport

Dla kąta:

\[
\alpha=2\pi f
\]

jednokrokowy transport powinien spełniać:

\[
q_{i+1}\approx R_\alpha q_i.
\]

### Cocycle

Dwa kolejne kroki powinny zgadzać się z jednym transportem podwójnym:

\[
q_{i+2}\approx R_{2\alpha}q_i.
\]

Nie wymagamy residualu zerowego, ale limity są zamrożone przed witness.

## 5. Narodziny wymiaru a dziecko kraty

Częstości żyją modulo jednego cyklu na komórkę. Niech istniejące niezależne moduły mają częstości:

\[
f_1,\ldots,f_r.
\]

Nowa częstość `g` jest dzieckiem, jeżeli dla ograniczonych współczynników całkowitych istnieje:

\[
g\approx \left|\sum_{j=1}^r k_jf_j\right|\pmod 1.
\]

Wtedy otrzymuje rolę:

```text
LATTICE_GENERATED_HARMONIC_OR_MIXED_CHILD
```

i nie zwiększa rangi.

Jeżeli nie należy do tej kraty i przechodzi wszystkie bramki, otrzymuje rolę:

```text
INDEPENDENT_VERTICAL_CORDON
```

oraz:

\[
\Delta\dim=1.
\]

Wymiar atlasu:

\[
\boxed{\dim_{atlas}=1+r}.
\]

To jest estymator rangi relacyjnej w tych światach syntetycznych, nie ogólna definicja wymiaru topologicznego.

## 6. Rekurencja

Po zaakceptowaniu kordonu jego przewidywana składowa jest odejmowana. Ten sam test jest stosowany do residualu wyższego rzędu. Dzięki temu możliwe są:

```text
rodzic niezależny
→ jego harmoniczne
→ dziecko mieszane dwóch rodziców
→ kolejny niezależny rodzic
```

Proces kończy się, gdy pozostała energia spada poniżej zamrożonego budżetu, kandydat nie przechodzi bramki albo osiągnięto jawny limit liczby niezależnych narodzin.

## 7. Certyfikat

Każdy kordon zapisuje:

- częstość na komórkę;
- udział energii;
- transfer discovery/holdout;
- przewagę nad nulem;
- równowagę dwóch twarzy;
- residual transportu i cocycle;
- relację z kratą;
- przyrost rangi;
- hashe dwóch módów jako pieczęcie integralności.

Hash nie jest semantyką. Dwie podobne relacje mogą mieć inne hashe; podobieństwo wynika z geometrii, transportu i zachowania, nie z równości adresu.
