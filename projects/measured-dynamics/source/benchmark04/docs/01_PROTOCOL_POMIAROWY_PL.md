# Protokół pomiarowy MRK v0.4

## 1. Cel

Sprawdzić, czy zamrożona gramatyka `RETURN/PORT/REFINE/EXTEND/BRANCH/CYCLE` wybiera użyteczne klasy napraw na danych, których mechanizm nie został skonstruowany przez generator MRK v0.3.

## 2. Zbiory

### Silverbox

Użyto `SNLS80mV.mat` z publicznego archiwum. Odtworzono indeksy oficjalnego loadera:

```text
arrow full:             [100:40575)
arrow no extrapolation: pierwsze 32000 próbek arrow
multisine:              [40650:127400)
train_val:              pierwsze 75% multisine
test multisine:         ostatnie 25% multisine
initialization:         50 próbek y
```

### Cascaded Tanks

```text
train_val: uEst / yEst, 1024 próbki
test:      uVal / yVal, 1024 próbki
Ts:        4 s
initialization: 50 próbek y
```

### Bouc–Wen

Kontrola lokalna, nie oficjalny test benchmarku:

```text
train seed: 31, 30000 próbek
validation seed: 47, 8000 próbek
test seed: 59, 8000 próbek
dt: 0.02
szum względny: 0.001
```

## 3. Freeze

Protokół został zapisany przed obliczeniem oficjalnych metryk testowych. SHA-256 po kanonicznej serializacji:

```text
9a461db4972f0227e101186bf23d7f3881ac2090baaee327ebb0d998f0e327ca
```

To lokalny seal, nie zewnętrzna prerejestracja. Przed sealem sprawdzono obecność plików, ich zakresy opisowe i zgodność splitów. Nie użyto ogona testowego do dopasowania, wyboru operacji, progów ani ridge. Seal obejmował plik `frozen_protocol.json`; nie był przedtestowym hashem całego kodu. Aktualne źródła są utrwalone dopiero w końcowym inwentarzu pakietu.

Przed pierwszym scoringiem testu wykonano jedną jawną poprawkę obliczeniową: usunięto poszukiwanie opóźnienia i zmniejszono deterministyczną liczbę wierszy dopasowania. Biblioteka operacji, hipotezy i progi nie zmieniły się. Zachowano poprzedni seal jako `protocol_seal_superseded_precompute.json`.

## 4. Rozwój

| Układ | Split rozwojowy | Okna walidacji | Maks. wierszy fit |
|---|---|---:|---:|
| Silverbox | 80/20 wewnątrz oficjalnego train_val | 3 × 2048 | 8000 |
| Cascaded Tanks | 70/30 wewnątrz uEst/yEst | 3 × 180 | 4000 |
| Bouc–Wen | osobny seed 47 | 3 × 1200 | 8000 |

Metryka wyboru: mediana free-run NRMSE.

## 5. Biblioteka

```text
RETURN  autoregresja po normalizacji
PORT    4 opóźnienia wejścia
REFINE  potęgi 2/3 i lokalne iloczyny
EXTEND  4 → 12 opóźnień
BRANCH  orientowane zawiasy na kwantylach 10/90%
CYCLE   sześć stanów pamięci + sprzężenia z y
```

Matched controls:

```text
PORT    wejście przesunięte kołowo o połowę rekordu
REFINE  stały bank losowych cech Fouriera
BRANCH  te same zawiasy w środkowych kwantylach 40/60%
CYCLE   pamięci nieorientowane i symetryczne
```

## 6. Kryterium przyjęcia

```text
relative validation gain >= 2%
window win rate >= 2/3
relative gain over matched control >= 5%
control window win rate >= 2/3
clip rate <= 0.1%
```

Z przechodzących operacji wybierana jest ta o największym zysku. Maksymalnie cztery rozszerzenia.

## 7. Hipotezy przed testem

- H1: Silverbox przyjmie `PORT` i `REFINE`, odrzuci `CYCLE`, a final poprawi test względem `PORT`.
- H2: Cascaded Tanks przyjmie `PORT` i `BRANCH`, a final poprawi test względem łańcucha bez `BRANCH`.
- H3: Bouc–Wen przyjmie `PORT` i `CYCLE`, a final poprawi niezależny seed względem ablacji `CYCLE`.
- H4: żadna operacja specjalizowana nie wejdzie bez przewagi nad matched control w co najmniej 2/3 okien.
- H5: końcowe symulacje pozostaną stabilne.

## 8. Zasada wyniku

Pełny PASS wymagał obu mierzonych benchmarków. PASS jednego benchmarku pomiarowego, dodatniej kontroli i wszystkich bramek integralności przy porażce drugiego benchmarku oznacza `PARTIAL_PASS`.
