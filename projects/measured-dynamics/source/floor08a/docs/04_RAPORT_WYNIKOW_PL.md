# 4. Raport wyników MRK v0.8A

## 4.1. Werdykt

```text
PASS_CONSERVATIVE_NO_BIRTH
32 / 32 wymaganych bramek PASS
32 / 33 wszystkich bramek PASS
9 / 9 testów jednostkowych PASS
```

Niespełniona bramka niewymagana:

```text
At least one autonomous floor crystallizes in unmodified raw measured data
```

## 4.2. Silverbox

Żaden z trzech liftów nie przekroczył progu `2.5%` w development.

| Głębokość | Mediana zysku | Zyski środowiskowe | Stabilność | Readback | Random q95 |
|---:|---:|---|---:|---:|---:|
| 1 | 0.346% | 0.373%, 0.358%, −0.010% | 0.960 | 0.891 | 0.125% |
| 2 | 0.170% | 0.380%, 0.168%, 0.118% | 0.978 | 0.579 | 0.085% |
| 3 | −0.014% | 0.425%, −0.029%, −0.028% | 0.949 | 0.658 | 0.073% |

Największy zysk odrzuconej osi na dwóch holdoutach wyniósł `0.735%`, znacznie poniżej zamrożonego progu `2.5%`. Wynik:

```text
NO_BIRTH
```

## 4.3. Cascaded Tanks

### Głębokość 1

Mediana zysku `−5.324%`; brak osi.

### Głębokość 2 — interesujący, lecz odrzucony kandydat

Development:

\[
[10.422\%,8.902\%,-15.627\%,11.463\%].
\]

Kierunek był stabilny:

\[
\chi=0.987594,
\qquad
\rho=0.911373.
\]

Nie przeszedł jednak dwóch najważniejszych bramek:

1. brak niezmienniczości — jedno środowisko miało `−15.627%`;
2. brak swoistości — mediana `9.662%` była niższa od `random q95 + margin = 11.743%`.

Na holdoucie okienkowym kandydat dawał:

\[
\Gamma_{\mathrm{canonical}}=10.752\%.
\]

Jednak kontrola ze zniszczoną topologią dawała:

\[
\Gamma_{\mathrm{destroyed}}=10.326\%.
\]

Margines wyniósł tylko `0.426` punktu procentowego, przy wymaganiu `1.5` punktu. Stage status:

```text
TOPOLOGY_SPECIFICITY_FAILED
```

W ciągłym free-runie:

| Model | RMSE |
|---|---:|
| baza | 0.331370 |
| kandydat depth-2 | 0.441044 |

\[
\Gamma_{\mathrm{free-run}}=-33.097\%.
\]

Clipping nie wystąpił. Kandydat poprawiał więc lokalny odczyt nauczycielski, ale nie zachowywał trajektorii.

### Baselines

| Model | NRMSE | Zysk względem bazy 12-lag |
|---|---:|---:|
| baza 12 lag | 0.134921 | — |
| 24 lag | 0.136002 | −0.802% |
| polynomial NARX | 0.126250 | +6.427% |
| odrzucony depth-2, okienkowo | 0.126424 | +10.752% względem odpowiedniej bazy diagnostycznej |

Dodatkowa pamięć sama nie wyjaśnia sygnału. Jednocześnie brak transferu free-run i brak swoistości nie pozwalają nazwać go piętrem.

## 4.4. Kontrola dodatnia rangi 1

Development:

- wybrana ranga: `[1]`;
- minimalny zysk środowiskowy: `27.846%`;
- mediana: `38.488%`;
- selection frequency: `1.0`;
- stabilność: `0.999868`;
- readback: `0.999769`.

Holdout:

\[
\Gamma_{\mathrm{floor}}=31.706\%,
\]

\[
\Gamma_{\mathrm{topology-destroyed}}=27.612\%.
\]

Oś uzyskała status `NECESSARY_AXIS`, a piętro `NECESSARY_FLOOR`.

## 4.5. Kontrola dodatnia rangi 2

Wybrana ranga: `[2]`.

Indywidualne zyski leave-one-axis-out:

\[
23.365\%,
\qquad
17.323\%.
\]

Pełne piętro:

\[
\Gamma_{\mathrm{floor}}=31.912\%,
\qquad
\Gamma_{\mathrm{destroyed}}=20.318\%.
\]

Obie osie mają niezależne witnessy konieczności.

## 4.6. Null

```text
selected_ranks = []
contextual_axes = false
NO_BIRTH
```

Detektor nie tworzy piętra wyłącznie z szumu na zmierzonym nośniku.

## 4.7. Prawie zdegenerowana podprzestrzeń

```text
singular ratio σ2/σ1:             0.999513
median minimum subspace cosine:   0.999995
median best axiswise cosine:      0.926593
```

Decyzja:

```text
RANK_2_SUBSPACE_NECESSARY_AXIS_BASIS_AMBIGUOUS
```

## 4.8. Reprodukowalność

- pełny wynik Cascaded Tanks został odtworzony dokładnie bitowo w JSON;
- diagnostyka Silverbox depth-1/SNLS została odtworzona z maksymalną różnicą `0.0`;
- rdzeń v0.7B i relacyjny lift zachowały dokładne hashe;
- 9/9 testów jednostkowych przeszło.

Zakres replayu jest jawnie ograniczony; pełna kosztowna faza discovery Silverbox nie została drugi raz przeliczona w całości w certyfikacie końcowym.
