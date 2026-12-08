# Testy i granice v0.4.5-dev

## Walidacja wykonawcza

```text
unit tests                         15/15 PASS
independent mathematical audit    10/10 PASS
frozen synthetic witness          23/23 PASS
extended stress audit             17/17 PASS
witness deterministic replay      byte-identical
integrity addresses               PASS
source genealogy hashes           PASS
```

Środowisko wykonania referencyjnego:

```text
CPython 3.13.5
Linux x86_64
standard library only
```

Kod deklaruje CPython `>=3.11`. Exact run na Pythonie 3.14.6 pozostaje do lokalnego potwierdzenia przez użytkownika.

## Główne światy

| Świat | Status | Wymiar | Narodziny | Dzieci |
|---|---|---:|---:|---:|
| pojedynczy sinus | PASS | 1 | 0 | 0 |
| harmoniczne tej samej fazy | PASS | 1 | 0 | 0 |
| `1 + √2` w jednej obserwacji | PASS | 2 | 1 | 1 |
| trzy niewspółmierne fazy w jednej obserwacji | PASS | 3 | 2 | 1 |
| niewspółmierna modulacja amplitudy | PASS | 2 | 1 | 1 |
| dwie zmienne tej samej fazy | PASS | 1 | 0 | 0 |
| dwie zmienne niezależne | PASS | 2 | 1 | 1 |
| trzy zmienne niezależne | PASS | 3 | 2 | 1 |
| para phase-locked | PASS | 1 | 0 | 0 |
| chirp jednej fazy | ROUTE | 1 | 0 | 0 |
| gładki szum bez porządku | ROUTE | 1 | 0 | 0 |
| funkcja bez zer | ROUTE | — | 0 | 0 |

## Precyzja odzyskanych modułów

### Dwie fazy

```text
oczekiwane √2−1         0.4142135624
odzyskane                0.4141944444
holdout explained        0.9532346591
order excess             0.9810072509
```

### Trzy fazy w jednym skalarze

```text
oczekiwane 2−√3          0.2679491924
odzyskane                0.2678888889

oczekiwane √2−1          0.4142135624
odzyskane                0.4141944444

mieszane dziecko         0.1461166667
współczynniki kraty      (-1, +1)
```

## Stress audit

### Detekcja słabego składnika

Amplitudy niewspółmiernej fazy:

```text
0.02, 0.04, 0.08, 0.16, 0.28
```

wszystkie zachowały oczekiwane zachowanie: jeden niezależny moduł; przy większej amplitudzie pojawiały się dodatkowe harmoniczne dzieci.

### Różne moduły

```text
φ, √3, e
```

zostały odczytane jako jeden nowy moduł. Stosunki całkowite `2` i `3` oraz para phase-locked nie zwiększyły wymiaru.

### Oczekiwane ROUTE

- cztery fazy w jednej funkcji;
- szybki chirp;
- dwa niezależne seedy gładkiego szumu;
- racjonalna relacja `3/2` przy granicy reprezentacji;
- zbyt krótka obserwacja.

## Najważniejszy wynik negatywny

Cztery niewspółmierne fazy zmieszane w jednej funkcji nie zostały rozdzielone. Program zwrócił:

```text
ROUTE_RESIDUAL_DOES_NOT_FORM_CANONICAL_VERTICAL_CORDON
DISCOVERY_HARMONIC_EXPLANATION_TOO_LOW
VERTICAL_TRANSPORT_RESIDUAL_TOO_LARGE
```

To jest obecna granica. Możliwe przyczyny:

- jedna para twarzy residualu nie wystarcza do rozdzielenia wielu nałożonych obrotów;
- dopasowanie zachłanne wymaga atlasu lokalnych podprzestrzeni zamiast jednego globalnego modu;
- descriptor bazowej komórki traci część informacji;
- potrzebny jest wyższy porządek transportu albo jawne rozszczepienie włókna.

Nie wolno interpretować ROUTE jako dowodu braku czwartego wymiaru.

## Zagrożenia ważności

1. Światy, parametry i progi są syntetyczne oraz ręcznie skonstruowane.
2. Discovery i holdout są chronologiczne, ale pochodzą z tej samej deterministycznej funkcji.
3. Nulle permutacyjne są nieliczne i stanowią test konstrukcyjny, nie formalną analizę statystyczną.
4. Ograniczona krata całkowitoliczbowa może błędnie połączyć bliskie moduły lub nie rozpoznać złożonego dziecka.
5. Maksymalnie trzy niezależne narodziny są limitem implementacji.
6. Nie wykonano danych realnych ani porównania z metodami referencyjnymi.
7. Wymiar atlasu jest rangą tej konstrukcji, nie dowodem wymiaru fizycznej przestrzeni stanu.

## Claim boundary

```text
SYNTHETIC RESULT        PASS — SOFTWARE WITNESS ONLY
SOFTWARE VALIDATION     PASS
REAL-SIGNAL RESULT      NOT RUN
GENERAL DIMENSION CLAIM BLOCK
DNA BIOLOGY CLAIM       BLOCK
QUANTUM CLAIM           BLOCK
RH CLAIM                BLOCK
CLINICAL CLAIM          BLOCK
```
