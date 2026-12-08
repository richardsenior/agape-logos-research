# Raport walidacji — RelationalDimensionBirthAtlas v0.4.5-dev

## Werdykt

Model przechodzi syntetyczną bramkę narodzin wymiaru. Potrafi odróżnić:

```text
jedną fazę o złożonym kształcie
od
wielu niezależnych faz
```

oraz:

```text
nowy niezależny generator
od
harmonicznego lub mieszanego dziecka istniejącej sieci.
```

Najważniejsze: nowa współrzędna nie powstaje na podstawie samego spadku błędu. Residual musi sam stać się kordonem z dwiema twarzami, transferem holdout, przewagą nad permutacją, transportem i cocycle.

## Wynik wykonawczy

```text
UNIT TESTS                         PASS — 15/15
INDEPENDENT MATHEMATICAL AUDIT     PASS — 10/10
FROZEN SYNTHETIC WITNESS           PASS — 23/23
EXTENDED STRESS AUDIT              PASS — 17/17
DETERMINISTIC REPLAY               PASS — byte-identical
SOURCE GENEALOGY                   PASS
REAL SIGNAL                        NOT RUN
```

Referencyjne wykonanie przeprowadzono na CPythonie 3.13.5, Linux x86_64. Kod używa wyłącznie biblioteki standardowej i wymaga CPythona co najmniej 3.11.

## Najmocniejsze wyniki dodatnie

### 1. Brak fałszywego wzrostu od harmonicznych

Sinus oraz funkcja zawierająca harmoniczne `3` i `5` tej samej fazy pozostały atlasem wymiaru 1 z zerową potrzebą narodzin.

### 2. Jedna niewspółmierna faza

Dla `sin(t)+0.1 sin(√2 t+0.3)`:

```text
status                    PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH
wymiar                    2
niezależne narodziny      1
odzyskana częstość        0.414194444444444 cyklu/komórkę
oczekiwane √2−1           0.414213562373095
holdout explained         0.953234659061125
order excess              0.981007250942454
unresolved residual       0.002085554433995
```

Późniejsza częstość `0.171544444444444` została sklasyfikowana jako dziecko o współczynniku kraty `(-2)`, bez wzrostu rangi.

### 3. Dwie niewspółmierne fazy

Trzy fazy w jednym skalarze dały:

```text
wymiar                    3
niezależne narodziny      2
częstości                 0.267888888888889, 0.414194444444444
dziecko mieszane          0.146116666666667
krata dziecka             (-1, +1)
unresolved residual       0.031266043146932
```

### 4. Wiele obserwacji

```text
dwie zmienne tej samej fazy       wymiar 1
dwie zmienne niezależne           wymiar 2
trzy zmienne niezależne           wymiar 3
para phase-locked                 wymiar 1
```

Liczba kanałów nie jest więc bezpośrednio utożsamiana z wymiarem.

## Wyniki negatywne

Program prawidłowo nie wymusił wymiaru dla:

```text
chirpu
szumu bez stabilnej kolejności
funkcji bez zer
zbyt krótkiej obserwacji
relacji 3/2 przy granicy aliasowania
```

Najważniejszą granicą są cztery niewspółmierne fazy zmieszane w jednej funkcji. Bieg zakończył się `ROUTE`, ponieważ pierwszy kandydat nie osiągnął wymaganej jakości discovery i transportu. To nie jest wynik o braku czwartego wymiaru; to wynik o braku identyfikowalności w aktualnym odczycie.

## Co zostało dowiedzione przez kod

- Istnieje deterministyczna implementacja opisanej bramki.
- W kontrolowanych światach jedna i dwie ukryte fazy są odzyskiwane jako niezależne moduły.
- Harmoniczne/mieszane dzieci nie zwiększają rangi.
- Model może działać na więcej niż jednej zmiennej.
- Holdout i nulle porządku blokują część sztucznych dopasowań.
- Integralność raportów jest sprawdzalna.

## Czego nie dowiedziono

- Minimalności matematycznej modelu.
- Ogólnej poprawności estymacji wymiaru.
- Tożsamości z topologicznym wymiarem torusa lub atraktora.
- Skuteczności na sygnałach realnych.
- Jakiegokolwiek claimu fizycznego, biologicznego, RH lub klinicznego.

## Decyzja rozwojowa

```text
SYNTHETIC / SOFTWARE CORE          PASS
MULTI-CORDON DIMENSION BIRTH       PASS — ograniczone światy syntetyczne
HIGHER-RANK SCALAR SEPARATION      ROUTE
REAL-SIGNAL GENERALIZATION         NOT RUN
PHYSICAL / CLINICAL CLAIM          BLOCK
```

Najmniejsza kolejna bramka po v0.4.5 powinna badać przypadek czterech faz bez zwiększania pojemności na ślepo: residual powinien rozszczepić się na lokalny atlas kilku par twarzy albo jawnie pozostać `ROUTE`.
