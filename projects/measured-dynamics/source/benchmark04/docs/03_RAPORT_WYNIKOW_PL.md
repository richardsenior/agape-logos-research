# Raport wyników MRK v0.4

## 1. Werdykt

```text
PARTIAL_PASS_MECHANISM_TRANSFER_WITH_EXTERNAL_LIMITATIONS
```

Wszystkie bramki integralności, przyczynowej izolacji i stabilności przeszły. Jedna z dwóch głównych bramek pomiarowych nie przeszła.

## 2. Łańcuchy wybrane przed testem

| Układ | Łańcuch | Mediana walidacyjnego NRMSE | PORT only | Ablacja centralnego mechanizmu |
|---|---|---:|---:|---:|
| Silverbox | `PORT→REFINE→EXTEND` | 0,00592 | 0,10039 | 0,10039 |
| Cascaded Tanks | `PORT→BRANCH→REFINE` | 0,23778 | 0,30482 | 0,29778 |
| Bouc–Wen | `PORT→CYCLE→EXTEND` | 0,28505 | 0,44243 | 0,55535 |

Ta różnorodność jest istotna: algorytm nie przypisał wszystkim układom jednego typu residualu.

## 3. Test zapieczętowany

| Zbiór | Model | RMSE | NRMSE | R² | Zysk vs ablacja |
|---|---|---:|---:|---:|---:|
| Silverbox multisine | final | 0,379 mV | 0,00698 | 0,999951 | +94,56% |
| Silverbox arrow full | final | 0,654 mV | 0,01223 | 0,999850 | +95,40% |
| Silverbox arrow bez ekstrapolacji | final | 0,387 mV | 0,00899 | 0,999919 | +94,13% |
| Cascaded Tanks | final | 0,75885 V | 0,35795 | 0,87187 | **−22,25%** |
| Cascaded Tanks | bez BRANCH | 0,62073 V | 0,29280 | 0,91427 | — |
| Bouc–Wen | final | 0,57932 | 0,29881 | 0,91071 | +62,80% |
| Bouc–Wen | bez CYCLE | 1,55733 | 0,80327 | 0,35475 | — |

Każda symulacja używała tylko pełnego wejścia i pierwszych 50 próbek wyjścia. Zastąpienie pozostałego ogona wyjścia wartością \(10^9\) nie zmieniło predykcji ani o jeden bit numeryczny w audycie (`max_abs = 0.0`).

## 4. Niepewność — audyt po odpieczętowaniu

Sparowany bootstrap całych bloków nie zmienia werdyktu, ale ocenia stabilność znaku różnicy.

| Porównanie final vs ablacja | Punkt | 95% CI | P(zysk > 0) |
|---|---:|---:|---:|
| Silverbox arrow full | +95,36% | 94,86–95,77% | 1,000 |
| Silverbox arrow bez ekstrapolacji | +94,04% | 92,72–94,91% | 1,000 |
| Silverbox multisine | +94,57% | 94,03–94,95% | 1,000 |
| Cascaded Tanks | −21,84% | −37,94–−7,02% | 0,0014 |
| Bouc–Wen | +62,78% | 54,01–69,84% | 1,000 |

Ujemny wynik zbiorników nie jest pojedynczą anomalią RMSE. Ablacja wygrywała w 70% niepokrywających się bloków 32-próbkowych.

## 5. Audyt standardowych reprezentacji — eksploracyjny

| Układ | ARX4 | ARX12 | polyNARX4 | polyNARX12 |
|---|---:|---:|---:|---:|
| Silverbox multisine [mV] | 6,964 | 6,941 | 0,477 | **0,379** |
| Cascaded Tanks [V] | 0,661 | 0,635 | 0,621 | **0,530** |
| Bouc–Wen [NRMSE] | 1,242 | 0,803 | 10,607* | 0,818 |

`*` polyNARX4 stał się niestabilny w długim free-run i uruchamiał clipping w 26,2% próbek.

Najważniejsza interpretacja:

- końcowy Silverbox jest dokładnie `polyNARX12`; sukces nie dowodzi przewagi nad dojrzałą identyfikacją nieliniową;
- w Cascaded Tanks eksploracyjny `polyNARX12` jest lepszy od zamrożonego łańcucha, ale został wybrany dopiero w audycie po teście i nie może zastąpić wyniku głównego;
- Bouc–Wen potrzebuje cechy pamięci, której standardowe gładkie NARX-y w tym budżecie nie przenoszą stabilnie.

## 6. Wynik metodologiczny

v0.4 potwierdziło:

1. możliwość wyboru różnej reprezentacji dla różnych dynamik;
2. rzeczywisty transfer gładkiego przekroju na Silverbox;
3. transfer orientowanej pamięci cyklu na niezależny seed Bouc–Wena;
4. pełną przyczynową izolację testu w implementacji.

v0.4 obaliło w bieżącej formie:

> „Jeżeli operacja przejdzie aktywny test na jednym ciągłym ogonie walidacyjnym i matched control, to reprezentuje stabilny typ residualu układu.”

Cascaded Tanks jest kontrprzykładem empirycznym.

## 7. Bilans bramek

```text
integrity / causality / stability: PASS
Silverbox measured transfer:      PASS
Cascaded Tanks measured transfer: FAIL
Bouc–Wen positive control:        PASS
pełny measured gate:              NOT PASSED
wynik końcowy:                    PARTIAL PASS
```
