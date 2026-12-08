# RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0.8

Pierwsza bramka, w której agent nie dostaje stabilnego `action_id`. Widzi tylko jeden ciągły, próbkowany ślad własnego ruchu oraz dwa nieprzezroczyste odczyty świata:

```text
tick
motor_position_2d
observer_view_0
observer_view_1
source_id
```

Ślad jest interpretowany jako ciągła krzywa odcinkami liniowa, próbkowana w całkowitych tickach. Nie są podawane nazwy gestów, liczba generatorów, stan świata, przemienność ani semantyka liczb pierwszych.

## Wynik

```text
STATUS                                  PASS
STATUS NAUKOWY                          SYNTHETIC NONCOMMUTATIVE WITNESS

próbki treningowe                       44 798
zamknięte epizody ruchu                  3 125
klasy gestów                                 5
stany ilorazowe                            625

uczone generatory ruchowe                    2
uczone odwrotności                           2
uczona tożsamość                             1

generator wewnętrzny P5 = [P2,P3]           PASS
generator wewnętrzny P7 = [P2,P5]           PASS
kolejne komutatory                           UNIT
unikalna postać normalna                     625/625

holdout: gesty                               432/432
holdout: końce słów                           54/54
AB różne od BA                              625/625 stanów
```

Dwa pierwszorzędowe gesty generują czterowymiarową postać normalną:

\[
q=P_2^aP_3^bP_5^cP_7^d,
\qquad
(a,b,c,d)\in(\mathbb Z/5\mathbb Z)^4.
\]

`P5` i `P7` nie są ręcznie podanymi działaniami. Powstają jako:

\[
P_5=[P_2,P_3]=P_2^{-1}P_3^{-1}P_2P_3,
\]

\[
P_7=[P_2,P_5]=P_2^{-1}P_5^{-1}P_2P_5.
\]

Następny poziom się zamyka:

\[
[P_2,P_7]=[P_3,P_7]=1.
\]

## Co oznacza `P5 → P7`

W tej wersji oznacza to **głębokość generowania relacji**:

```text
P2, P3   bezpośrednie klasy własnego ruchu
P5       krzywizna / komutator dwóch ruchów
P7       komutator ruchu z już odkrytą krzywizną
```

Nie oznacza to, że para bliźniacza 5 i 7 ma wykazaną rolę fizyczną. Kontrola dowodzi, że dowolne przepisanie adresów pierwszych pozostawia wszystkie predykcje bez zmian. Pierwsze są tutaj kanonicznymi adresami, nie przyczynami algebraicznej struktury.

## Najważniejsze rozstrzygnięcie

Pojedyncza deterministyczna relacja sama tworzy tylko swoje potęgi. Jej potęgi komutują, więc nie powstaje nowy niezależny kierunek. Nowe generatory mogą pojawić się trzema drogami:

1. przez rozszczepienie włókna wystąpień, gdy te same powierzchniowe relacje mają różne przyszłości;
2. przez nieprzemienne złożenie kilku relacji — komutator;
3. przez skompilowanie zamkniętej pętli do jednego generatora wyższej warstwy.

v0.8 implementuje dokładnie drogę drugą i zachowuje pamięć kontekstów drogi pierwszej.

## Uruchomienie

```bash
python -m pip install dist/rnql_developmental_motor_trace_learner-0.8.0-py3-none-any.whl
rnql-dev-motor-trace report
```

W repozytorium:

```bash
PYTHONPATH=src python -m rnql_developmental_motor_trace_learner report
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Granica claimu

To jest dokładny, syntetyczny świadek mechanizmu. Świat jest skończony i deterministyczny, ma unikalny powracający punkt spoczynku ruchu, pełne pokrycie krawędzi treningowych, ścisłą lukę nuisance–zmiana świata oraz algebraiczną klasę nilpotentną stopnia 3. Wynik nie dowodzi biologicznej teorii neuronu, świadomości ani szczególnej fizycznej roli liczb bliźniaczych.
