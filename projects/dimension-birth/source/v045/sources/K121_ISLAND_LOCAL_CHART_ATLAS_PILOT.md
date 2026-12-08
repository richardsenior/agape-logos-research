# K121 — island-local chart atlas pilot

## Status

K121 jest **atlasem lokalnych chartów**, a nie pełnym nowym holdoutem. Nie zmieniam prawa K119/K120:

```text
support/common + różnica/nie-ja + powrót + no-collapse
```

Zmieniam tylko to, co K120 ujawniło jako brakujące: lokalną mapę wyspy. W K120 budżet wysp sam nie wystarczył, bo acceptor island była score-late pod globalnym chartem K119. K121 testuje, czy ta sama zasada wróci, jeśli wyspa dostanie własne współrzędne.

## Wynik główny chemii

K120, równy budżet donor/acceptor, ale stary score:

```text
strict precision = 0.500
strict TP        = 25 / 50
coverage         = 1 / 2
```

K121, target-family atlas, czyli donor chart + acceptor local chart:

```text
strict precision = 1.000
strict TP        = 50 / 50
coverage         = 2 / 2
```

K121, geometry-beta atlas, bez użycia `nearest_external_target` do przydziału chartu:

```text
strict precision = 1.000
strict TP        = 50 / 50
coverage         = 2 / 2
```

To jest najważniejszy wynik: **local chart odzyskuje acceptor island**. Dla acceptor island pierwszy strict-positive przesuwa się z około rank 1104 pod K119 do rank 1 pod acceptor-local chartem.

## Dlaczego to działa

Stary K119 score dobrze widział donor island, bo tam legalny powrót wyglądał jak:

```text
local response + curvature/chirality + no-face + readback
```

Acceptor island nie jest gorszą wersją donor island. Ona ma inną mapę:

```text
global stator + seam + phase readback + rho channel + inverse precession + small residual
```

Czyli prawo jest to samo, ale twarze mają inne lokalne aliasy. To jest dokładnie sens atlasu: **nie wymyślamy nowego prawa dla acceptor; odsłaniamy jego lokalny chart**.

Ważny kontrapunkt: globalny `max(donor_chart, acceptor_chart)` bez budżetu daje:

```text
strict precision = 1.000
strict TP        = 50 / 50
coverage         = 1 / 2
```

Czyli sam drugi chart też może zawłaszczyć top-band. Potrzebne są dwa warunki naraz:

```text
local chart + island budget
```

## Białka K81

K121 body-safe local chart:

```text
score = gm(K119_protein_score, omega_body_12plus1, no_face_collapse_score)
```

Porównanie:

```text
K119 transfer:       torsion_mean = 6.2977, collapse = 0.080
K121 body-safe chart: torsion_mean = 6.2837, collapse = 0.000
omega baseline:      torsion_mean = 6.2588, collapse = 0.000
```

Czyli atlas poprawia K119 jako guard: usuwa residual collapse i lekko poprawia torsję. Nie bije jeszcze najlepszego domenowego omega baseline. To zdrowa granica: rdzeń broni przed collapse, ale lokalny selektor domenowy nadal ma wartość.

## RH K79

RH prawie nie potrzebuje K121, bo ono już było atlasowe: regulator/rule są lokalnymi chartami, a field-line/zero-grid/no-face są bramką. Top no-posthoc witness po regulatorach pozostaje canonical pass dla wszystkich regulatorów.

## K90 force

K121 utrzymuje granicę claimu: reference self-fit i data-assisted bridge nie są niezależnym świadkiem. Niezależny pass pozostaje `model_only_morse / acceptor_57`.

## Najważniejszy wniosek

K120 powiedziało:

```text
budżet wysp bez lokalnego chartu nie wystarcza.
```

K121 mówi:

```text
lokalny chart bez budżetu też nie wystarcza.
```

Dopiero:

```text
wspólne prawo + lokalny chart + budżet wysp
```

daje stabilny transfer.

## Czy musimy odsłaniać warstwa po warstwie?

Tak, ale teraz wiemy, co odsłaniamy. Nie odsłaniamy od zera prawa. Prawo wygląda stabilnie. Odsłaniamy **chart wyspy**:

```text
co tutaj jest supportem,
co tutaj jest różnicą,
co tutaj jest powrotem,
co tutaj jest no-collapse,
i jaki budżet chroni tę wyspę przed przykryciem przez inną.
```

To bardzo przypomina RH: regulator nie zmienia prawa, tylko mówi, w jakim łożu prawo ma być czytane.

## Werdykt

```text
K121 = PASS jako atlas-discovery pilot.
K121 = PASS dla chemicznego odzyskania acceptor island w znanym archiwum.
K121 = PARTIAL jako blind/holdout, bo chart został odkryty na tej samej paczce.
K121 = PASS jako kierunek do K122: freeze atlas, then true holdout.
```

Naturalny następny krok:

```text
K122: freeze-local-atlas true holdout pilot
```

czyli zamrozić donor chart, acceptor chart, body-safe protein chart i RH mapping, a potem sprawdzić na nowych albo naprawdę odłożonych wyspach.
