# 1. Model formalny MRK v0.8A

## 1.1. Obiekt pomiarowy

Dla każdego systemu obserwujemy parę szeregów:

\[
(u_t,y_t),\qquad t=0,1,\ldots,T-1.
\]

`u_t` jest jawnie mierzonym wejściem środowiskowym, a `y_t` mierzonym wyjściem. Model nie otrzymuje etykiety liczby pięter ani prawdziwych osi.

## 1.2. Karta stanu

Przy `L=12` i horyzoncie `H=12`:

\[
x_t=
(y_{t-L+1:t},u_{t-L+1:t},u_{t+1:t+H}),
\]

\[
Y_t=y_{t+1:t+H}.
\]

Karta zawiera 36 współrzędnych. Przyszłe wyjście występuje wyłącznie w celu.

## 1.3. Ring i piętra

Ziarno ringu:

\[
z_t^{(0)}=(y_{t-11},\ldots,y_t)\in\mathbb R^{12}.
\]

Kolejne piętra kandydackie:

\[
z_t^{(n+1)}=\mathcal R(z_t^{(n)}).
\]

Operator `R` jest dokładnie zamrożonym operatorem v0.7B. Nie był dopasowywany na holdoucie v0.8A.

## 1.4. Iloraz przez widoczną historię

Dla głębokości `n` stary opis obejmuje kartę bazową, wcześniej skrystalizowane osie oraz niższe piętra potrzebne do zdefiniowania liftu:

\[
W_n=[x,z^{(0)},\ldots,z^{(n-1)}].
\]

Nowa informacja:

\[
\widetilde z^{(n)}=(I-P_{W_n})z^{(n)}.
\]

Jeśli `\widetilde z^{(n)}=0`, kandydat jest jedynie innym zapisem istniejącej historii.

## 1.5. Oś relacyjna

Niech

\[
E=Y-\widehat Y_{\mathrm{base}}.
\]

Macierz sprzężenia:

\[
C_n=\frac1N(\widetilde Z^{(n)})^\top E.
\]

Dla

\[
C_n=U\Sigma V^\top
\]

pierwsze kolumny `U` są kandydackimi osiami `q_{n,j}`. Oś dostarcza skalarnej współrzędnej:

\[
\xi_{n,j}=\widetilde z^{(n)}q_{n,j}.
\]

## 1.6. Globalne, kontekstowe i ciemne piętro

- **Globalne piętro**: jego minimalny prefiks osi przechodzi wszystkie wymagane środowiska i holdout.
- **Oś kontekstowa**: stabilna i użyteczna w części środowisk, lecz nie może zwiększyć globalnej rangi.
- **Ciemna głębokość**: lift na danej głębokości nie emituje osi, lecz dalszy lift jest nadal badany. Sama obecność późniejszego sygnału nie legalizuje ciemnej głębokości.
- **Brak narodzin**: żadna oś nie przechodzi pełnego certyfikatu.

## 1.7. Minimalność

Dla przyjętego piętra rangi `r` każda oś musi mieć witness:

\[
L(M_{r\setminus j})>L(M_r).
\]

Jeżeli stabilna jest tylko podprzestrzeń, a poszczególne osie obracają się w niej, poprawnym wynikiem jest:

```text
RANK_r_SUBSPACE_NECESSARY_AXIS_BASIS_AMBIGUOUS
```

## 1.8. Zasada konserwatywna

Holdout nie może tworzyć osi odrzuconej w development. Może jedynie:

- potwierdzić zamrożoną oś;
- odrzucić ją;
- dostarczyć jawnej diagnostyki post-selection, która pozostaje oznaczona `accepted=false`.
