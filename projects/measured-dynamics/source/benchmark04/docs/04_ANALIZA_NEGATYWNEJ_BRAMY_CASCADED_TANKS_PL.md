# Cascaded Tanks — analiza negatywnej bramy `BRANCH`

## 1. Co się wydarzyło

Na rozwoju:

```text
PORT:                 NRMSE 0.30482
PORT + REFINE:        NRMSE 0.29778
PORT + EXTEND:        NRMSE 0.28712
PORT + BRANCH:        NRMSE 0.27546
PORT + BRANCH+REFINE: NRMSE 0.23778  ← wybrany
```

`BRANCH` spełnił wszystkie zamrożone warunki i przewyższył central-threshold control.

Na oficjalnym teście:

```text
PORT + BRANCH + REFINE: RMSE 0.75885 V
PORT + REFINE:          RMSE 0.62073 V
```

Zysk finalnego modelu względem ablacji:

```text
−22.25%
```

## 2. Przesunięcie środowiska

Progi `BRANCH` po retreningu na pełnym uEst/yEst:

```text
y low  = 3.1614 V
y high = 9.3351 V
u low  = 1.7214 V
u high = 4.0730 V
```

Częstości aktywacji:

| Segment | y high | y low | u high | u low |
|---|---:|---:|---:|---:|
| development train | 5,17% | 8,80% | 8,38% | 7,12% |
| development validation | **21,43%** | **12,99%** | **13,96%** | **16,88%** |
| official test | 8,11% | 3,61% | 6,15% | 12,30% |

Walidacyjny ogon był wyjątkowo bogaty w skrajne stany. Z tego powodu orientowane zawiasy miały wiele okazji do wykazania lokalnego zysku, którego nie utrzymały w innym rozkładzie reżimów.

Testy KS między walidacją rozwojową i oficjalnym testem:

```text
u:  D = 0.1169, p = 0.0028
y:  D = 0.1358, p = 0.00028
dy: D = 0.0747, p = 0.134
```

Nie są to dowody przyczynowe, ale wskazują przesunięcie rozkładów poziomu i wejścia.

## 3. Gdzie `BRANCH` szkodził

Na obszarze, w którym żaden skrajny zawias nie był aktywny:

```text
final RMSE:    0.7698 V
ablacja RMSE:  0.5849 V
zmiana:       −31.60%
```

W niskim ogonie `y` cecha pomagała:

```text
final RMSE:    0.3242 V
ablacja RMSE:  0.4553 V
zmiana:       +28.80%
```

Problemem nie jest zatem całkowicie bezsensowna cecha. Problemem jest to, że lokalny zysk na rzadkich gałęziach został okupiony pogorszeniem dynamiki bazowej na większości trajektorii.

## 4. Dlaczego nie poprawiono modelu

Po odczycie testu widać, że eksploracyjny `polyNARX12` daje 0,5301 V i jest lepszy od wybranego łańcucha. Zastąpienie nim modelu byłoby jednak wykorzystaniem testu do wyboru reprezentacji. Dlatego wynik główny pozostaje 0,75885 V i FAIL.

## 5. Co negatywny wynik wnosi do teorii

`BRANCH` było rozpoznane jako minimalna lokalna naprawa na jednym środowisku walidacyjnym, ale nie jako niezmienniczy mechanizm układu. Należy więc rozdzielić:

\[
\operatorname{type}_{M,E}(r)
\]

— typ residualu względem modelu i środowiska \(E\), od

\[
\operatorname{type}^{\rm inv}_{M}(r),
\]

— typu zachowanego w rodzinie środowisk.

Kandydat na definicję:

\[
\operatorname{type}^{\rm inv}_{M}(r)=a
\]

tylko wtedy, gdy \(a\) przechodzi w większości rozłącznych środowisk, nie ma dużej ujemnej porażki w żadnym środowisku i przewyższa matched control przy porównywalnym pokryciu aktywacji.

## 6. Właściwa poprawka na v0.5

Nie stroić `BRANCH` na teście. Zmienić wcześniej sam certyfikat:

1. dzielić development na wiele bloków/reżimów;
2. stosować leave-one-environment-out;
3. wymagać dodatniego zysku w co najmniej 4/5 środowisk;
4. karać dyspersję i najgorszy przypadek;
5. kontrolować pokrycie aktywacji cech;
6. zamrozić nowy protokół przed nietkniętym, kolejnym benchmarkiem.
