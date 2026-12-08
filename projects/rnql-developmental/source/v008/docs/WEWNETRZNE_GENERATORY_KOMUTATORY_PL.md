# Wewnętrzne generatory, komutatory i relacja P5 → P7

## Czy jedna relacja sama rodzi nowe generatory?

Nie w wersji absolutnej. Jedna odwracalna relacja `R` generuje rodzinę:

\[
\ldots,R^{-2},R^{-1},1,R,R^2,\ldots
\]

Wszystkie jej potęgi komutują:

\[
[R^m,R^n]=1.
\]

To jest jeden kierunek cykliczny, nie nowy wymiar.

Nowy kierunek pojawia się, gdy zachodzi co najmniej jedno z trzech zjawisk:

1. ten sam powierzchniowy token ma kilka predykcyjnie różnych włókien;
2. dwie relacje nie komutują;
3. cała pętla zostaje skompilowana jako generator wyższej warstwy.

## Pierwszy generator wewnętrzny

Dla dwóch ruchów:

\[
P_2,
\qquad
P_3
\]

porównujemy dwie drogi:

\[
P_2P_3
\quad\text{i}\quad
P_3P_2.
\]

Ich relacyjna różnica jest komutatorem:

\[
P_5=[P_2,P_3]
=P_2^{-1}P_3^{-1}P_2P_3.
\]

`P5` nie jest nowym fizycznym przyciskiem. Jest efektem zamkniętej sekwencji istniejących ruchów. Mierzy nieprzemienność, czyli krzywiznę działania.

## Następna głębokość

Teraz sprawdzamy, czy pierwotny ruch komutuje z odkrytą krzywizną:

\[
P_7=[P_2,P_5].
\]

W świadku `P7` jest niezerowe. Oznacza to, że krzywizna sama zmienia się pod transportem wzdłuż `P2`.

Następny poziom znika:

\[
[P_2,P_7]=[P_3,P_7]=1.
\]

Wieża zamyka się na głębokości 3.

## Cztery wymiary z dwóch ruchów

Każdy stan ma jednoznaczną postać:

\[
P_2^aP_3^bP_5^cP_7^d,
\qquad
a,b,c,d\in\mathbb Z_5.
\]

Dwa bezpośrednie kanały ruchu tworzą zatem cztery niezależne współrzędne relacyjne:

- dwie dostępne w pierwszym rzędzie;
- jedną dostępną przez pętlę komutatora;
- jedną dostępną przez pętlę zagnieżdżoną.

Jest to dyskretny odpowiednik idei z teorii sterowania: nawiasy Liego pól sterujących mogą otwierać kierunki, których nie daje żadne pojedyncze pole.

## Czy 5 i 7 są ważne dlatego, że są bliźniacze?

Nie zostało to wykazane. W v0.8 adresy przypisano według głębokości:

```text
P2, P3   generatory bezpośrednie
P5       pierwszy komutator
P7       komutator zagnieżdżony
```

Po zamianie adresów na `101,103,107,109` wszystkie działania i predykcje są identyczne. Aktualnie znaczenie ma diagram generowania, nie odstęp `7-5=2`.

Aby bliźniaczość uzyskała status naukowy, musiałaby przewidzieć nową strukturę, której nie zachowuje dowolne przepisanie etykiet.
