# Protokół badawczy v0.25C

## Pytanie

Czy pełny winding musi wytwarzać dokładnie jeden nieredukowalny carry, czy liczba carry zależy od liczby niezależnych różnic, które zmieniają przyszłość relacji?

## Definicja operacyjna

Dla residualnego stanu relacji `r` i horyzontu pełnych powrotów `H` budowana jest dokładna mapa:

\[
\mathcal O_H:r\longmapsto (y_0,y_1,\ldots,y_{H-1}).
\]

Liczba carry jest definiowana jako:

\[
k_H=\operatorname{rank}_{\mathbb Q}(\mathcal O_H).
\]

Jest to minimalny wymiar statystyki `z=Rr`, przez którą cała przyszłość faktoryzuje się dokładnie:

\[
\mathcal O_H=DR.
\]

## Train / holdout

- treningowe horyzonty: `1…5` pełnych powrotów;
- holdout: `6…8` pełnych powrotów;
- certyfikacja wymaga plateau rzędu przed freeze;
- ta sama baza predykcyjna musi dokładnie rekonstruować holdout;
- kontrola sześciokanałowa ujawnia nowy kierunek dopiero na holdoucie i powinna zostać odrzucona.

## Perspektywa

Każda domena jest testowana po odwracalnych całkowitych zmianach chartu. Rząd ma pozostać niezmienny, a przyszłość przemapowanego stanu ma być identyczna.

## Zegar

Jeden krok residualnej dynamiki może nastąpić dopiero po pełnym słowie powrotu niższej obręczy. Przecięcia zer nie są osobnymi carry.

## Kryteria zaliczenia

1. dokładna faktoryzacja train;
2. plateau rzędu;
3. dokładna rekonstrukcja holdoutu;
4. brak nowych kierunków na holdoucie;
5. niezmienniczość po rechartingu;
6. kontrola późnego ujawnienia musi zostać odrzucona;
7. LIFT dla wybranego `k` musi mieć dokładny readback;
8. kernel nie może zawierać nazwanych stałych ani oczekiwanych rang.
