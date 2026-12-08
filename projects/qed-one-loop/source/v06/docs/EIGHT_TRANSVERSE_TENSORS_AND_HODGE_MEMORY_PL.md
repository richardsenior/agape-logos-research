# Osiem tensorów a osiem pamięci Hodge’a

W poprzedniej wersji ślad 12 trajektorii rozkładał się jako `12=3+1+8`. Jednopętlowy vertex ma osiem tensorów poprzecznych, więc prerejestrowano hipotezę `8 vertex = 8 cycle memory`.

Hipoteza jeden-do-jednego nie przeszła.

```text
pełna ranga tensorów:          8
ranga skierowanych bloków:     7
ranga residualu Hodge’a:       7
ranga diagonal+transfer:       8
alignment nullspace z T1:      1.000000000000
```

`T1` jest skalarny w przestrzeni spinora. Dla różnych, ortogonalnych kotwic `P_j I P_i = 0`, więc nie tworzy transferu. Nadal ma dużą normę diagonalną i zmienia lokalną odpowiedź kotwic.

Najlepsza obecna interpretacja:

```text
8 transverse = 1 aktualizacja łoża + 7 kierunków transferu
```

Ośmiowymiarowa pamięć Hodge’a opisuje graf skierowanych historii. Pełny vertex ma dodatkową informację diagonalną, fazową i Lorentzowską. Równość wymiarów nie jest dowodem tożsamości obiektów.
