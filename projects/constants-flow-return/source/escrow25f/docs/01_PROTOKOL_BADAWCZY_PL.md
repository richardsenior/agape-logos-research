# Protokół badawczy v0.25F

## Pytanie

Czy dokładny quotient z relacyjnym escrow może podejmować decyzję `SEAL / HOLD / REOPEN` przy skończonej rozdzielczości i skończonej energii, bez wpisania progu dla złamania symetrii?

## Zamrożona kolejność

1. Odtworzyć dokładny quotient i pełną orientowaną parę escrow z v0.25E.
2. Generować return wyłącznie z lokalnych ścinań i sprzężeń.
3. Wyprowadzić promień błędu z ograniczenia sensora i kwantyzacji.
4. Z dokładnego dekodera escrow utworzyć ortonormalny bank dwóch sond.
5. Zmierzyć pełną macierz odpowiedzi modułu przy ograniczonym błędzie.
6. Zastosować nierówność Weyla do zbudowania przedziałów wartości singularnych.
7. Porównać dolną i górną granicę wpływu na przyszłość z jednym promieniem rozdzielczości.
8. W strefie nierozstrzygalnej zachować poprzedni stan.
9. Przed `REOPEN` sprawdzić osobno energię sondy i pamięci.
10. Podczas `SEAL` nadal aktualizować dokładny escrow.
11. Wykonać kontrole holdout, szumu, rechartu, jednostek, orientacji i refinowania.

## Zakazane skróty

Kernel nie otrzymuje progu `epsilon_open`, progu `epsilon_close`, wartości oczekiwanej decyzji, p-value, funkcji wagowej ani prawa do wyrzucenia escrow.
