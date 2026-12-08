# Raport v0.9B

## Cel

Sprawdzić, czy usunięcie sztucznego kodowania stanu w A/C/G/T zmienia działanie benchmarku histeretycznego.

## Wynik

Wszystkie wymagane bramki przeszły. Jedyna otwarta bramka dotyczy zewnętrznego publicznego benchmarku.

```text
mediana NRMSE 3 s:             0.0503118
p90 NRMSE 3 s:                 0.0812698
energia pętli:                 0.160496
port cosine:                   0.988585
DNA edit:                      0.0
pokrycie ±2σ:                  0.971761
```

## Wniosek metodologiczny

Pełny genom z `v0.9` był serializatorem, nie mechanizmem predykcyjnym. Jego usunięcie nie zniszczyło modelu.

Topologiczne DNA zmian twarzy jest stabilnym i czytelnym deskryptorem, lecz jego bezpośredni wkład do predykcji w obecnym benchmarku jest mały:

```text
trajektoria + stan:     0.0503118
bez trasy DNA:          0.0504910
```

Wniosek nie brzmi „DNA nie ma znaczenia”. Brzmi:

> W tej wersji historii histeretycznej zasadniczą informację niesie jawny stan ciągły. Trzeba dopiero znaleźć uniwersalny kod, który sam tworzy operator i steruje wykonaniem, zanim nazwiemy go pełnym DNA modelu.
