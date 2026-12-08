# Kod i struktura

```text
src/rnql_developmental_motor_trace_learner/
├── model.py          niemutowalne typy danych
├── exact.py          NWD, metryki całkowite, kanonizacja
├── motor.py          rest, segmentacja, słowo stycznych
├── quotient.py       iloraz odczytów na stany
├── actions.py        permutacje, odwrotności, komutatory, normal form
├── group.py          ukryty syntetyczny świadek UT(4,Z5)
├── world.py          generator ciągłego śladu i holdoutu
├── learner.py        trening, predykcja i odślepienie
├── memory.py         włókno kontekstów minimalnej relacji
├── controls.py       kontrole negatywne i gauge
├── kernel_bridge.py  compiler/decompiler/runtime v0.1
├── report.py         raport kanoniczny
├── serialization.py  deterministyczny JSON
└── cli.py            polecenie rnql-dev-motor-trace
```

## Granica learner–truth

`world.py` zna ukryte nazwy `A`, `B`, ich macierze i targety holdoutu. Funkcja `learn()` przyjmuje wyłącznie `TraceStream`. `predict_holdout()` nie przyjmuje `HiddenTruth`. Nazwy są czytane dopiero przez `score_holdout()`.

## Brak zmiennoprzecinkowości

Kod normatywny używa liczb całkowitych, porządków skończonych, permutacji i SHA-256. Nie ma tolerancji, optymalizatora ani progu dopasowanego do targetu.
