# Zamrożone gałęzie zewnętrzne — nieużyte w v0.29E

## Gałąź `6k−1 / 6k+1`

Do generatora, ewaluatora ani progów v0.29E nie wprowadzono:

- liczb pierwszych;
- osi `6k`;
- kodów `00`, `01`, `10`, `11`;
- par bliźniaczych;
- wyników wcześniejszych eksperymentów arytmetycznych.

Na przyszły test pozostaje zamrożona interpretacja:

```text
11 — obie strony 6k±1 pierwsze, most bliźniaczy
10 — aktywna tylko strona 6k−1
01 — aktywna tylko strona 6k+1
00 — brak aktywnej strony; długości serii 00 trzeba zachować
```

Wcześniejsze testy wskazywały, że serie `00` przechowują informację o przerwach, więc nie wolno usuwać ich bez zachowania długości.

Późniejsza bramka ma sprawdzić bez wbudowania tego kodu, czy relacja liczb sama wytwarza dwa publiczne porty wokół osi `6k`, czterostanowy alfabet i pętlę zgodną z obecną strukturą `C2×C3`. Zbieżność nie może być ogłoszona na podstawie samych liczb `4`, `6` albo `12`.

## Gałąź cząstek elementarnych

W v0.29E nie użyto nazw, parametrów ani rodzin cząstek. Zamrożona hipoteza brzmi jedynie:

> kod powinien pojawić się dopiero w tej warstwie relacyjnej, która ma dostateczne łoże do stabilnego domykania transformacji i portów.

Późniejszy test powinien podać anonimowe dane relacyjne wielu warstw i sprawdzić, na której z nich pierwszy raz pojawia się pełny certyfikat kodu. Nie wolno zaczynać od założenia, że tą warstwą muszą być cząstki elementarne.
