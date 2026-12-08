# Zewnętrzny holdout zer ζ

## Hipoteza

Zera 37–84 podzielono na osiem kolejnych bloków po sześć zer. Każdy blok tworzy ramę 12×12. Hipoteza mocna zakładała, że blok o tym samym indeksie co warstwa ułatwi przewidzenie śladu tej warstwy.

## Kontrole

Każda rodzina używa identycznego predyktora: pięć warstw treningowych, trend afiniczny kodu w logarytmie skali, dekodowanie w ramie warstwy holdout i wspólna projekcja na simplex.

Porównano bloki ζ, permutowane bloki ζ, punkty Grama, równe częstotliwości, losowe częstotliwości, ramy ortogonalne, trend natywny i ostatnią wartość.

## Wynik

```text
ζ median trace error:       2.221753
native median trace error:  0.046554
canonical order percentile: 0.875244
```

Mocna hipoteza nie przeszła.

## Wynik pozytywny

Każdy blok jest pełnego rzędu. Kumulacja ośmiu bloków poprawiła odporność na szum `8.751×`.

Zera mogą więc być dodatkowymi soczewkami lub adresami readbacku. Nie uzyskały w tym teście statusu semantycznego operatora zastępującego Gaussa/Hodge’a.
