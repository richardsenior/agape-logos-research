# 2. Protokół pomiarowy MRK v0.8A

## 2.1. Zbiory

### Silverbox

Publiczny zapis elektronicznego układu nieliniowego. Development pochodzi z bloków `4..27` zbioru `SNLS80mV`. Trzy środowiska rozwojowe zawierają po osiem bloków. Holdout obejmuje:

- niewidziany segment SNLS;
- osobny plik `Schroeder80mV`.

Wszystkie przesunięcia i skale pochodzą z development. Dla Schroedera zachowano dozwolony gauge początkowego wyjścia odziedziczony z v0.6C.

### Cascaded Tanks

Development pochodzi z `uEst/yEst` i jest dzielony chronologicznie na cztery środowiska. Holdout pochodzi z osobnego `uVal/yVal`. Skale ustalono wyłącznie na `uEst/yEst`.

## 2.2. Podział i brak przechodzenia przez granice

Okno nie może przekroczyć granicy zadeklarowanego bloku lub okresu. Group IDs służą również do resamplingu stabilności.

## 2.3. Zamrożone parametry

```text
ring / historia y:             12
historia u:                    12
znane przyszłe u:              12
horyzont y:                    12
maksymalna głębokość:          3
maksymalna liczba osi/piętro:  3
MDL gain:                      0.025
selection frequency:           0.72
direction cosine:              0.82
orbit readback:                0.88
random controls:               32
random margin:                 0.0075
topology margin:               0.015
holdout axis gain:             0.025
holdout random margin:         0.005
```

## 2.4. Kontrole

1. **Measured-carrier rank 1** — jedna relacyjna oś zostaje wstrzyknięta do celu, ale nośnik stanu pozostaje rzeczywistym Silverbox.
2. **Measured-carrier rank 2** — dwie niezależne osie.
3. **Null** — zamrożony odczyt liniowy plus niezależny szum; nie ma nowej osi.
4. **Near-degenerate subspace** — dwie niemal równe wartości singularne; wymagana jest poprawna ranga przy abstencji co do konkretnej bazy.
5. **Topology-destroyed** — ten sam budżet reprezentacji ze zniszczonym sąsiedztwem ringu.
6. **Matched random** — kierunki losowe o tym samym wymiarze.
7. **Extra memory** i **polynomial NARX** — konwencjonalne odniesienia na Cascaded Tanks.

## 2.5. Charakter seala

Protokół ma lokalny charakter integralności. Nie jest niezależną prerejestracją, ponieważ dane i część wyników benchmarków były wcześniej używane w projekcie. Dlatego v0.8A jest audytem retrospektywnym, choć kod rozdziela selection od holdout diagnostics.

## 2.6. Reguła werdyktu

`PASS_CONSERVATIVE_NO_BIRTH` wymaga jednocześnie:

- braku osi na surowych danych;
- poprawnego rank-1 i rank-2 w kontrolach dodatnich;
- braku osi w null;
- poprawnej abstencji w kontroli zdegenerowanej;
- braku ponownego wyboru na podstawie holdoutu;
- integralności i reprodukowalności.
