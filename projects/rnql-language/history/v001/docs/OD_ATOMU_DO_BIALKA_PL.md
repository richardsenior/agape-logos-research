# Jak język przechodzi od liczby do atomu i białka

Uniwersalne są składnia, typy, porty i status odpowiedzi. Payload domenowy pozostaje różny.

## Liczby

Pytanie o liczbę wybiera namespace, typowaną kompozycję, nośnik i runtime. Nagie liczby złożone nie są zdaniami.

## Atom

Wbudowany świadek pyta o różnicę dwóch source-locked kanałów wodoru. Wymagane są:

```text
system      = wodór
środowisko  = próżnia
obserwator  = wspólna konwencja rejestrów F=1
interakcja  = porównanie dwóch przejść
obserwabla  = różnica częstotliwości
```

Brak kanału lub konwencji daje `BLOCK`.

## Peptyd

Pytanie o `GAS` korzysta z dokładnych formuł glicyny, alaniny i seryny oraz reguły kondensacji. Zwraca:

```text
C8H15N3O5
2 wiązania peptydowe
96 synonimicznych historii DNA
```

Jeden token chemiczny nie kasuje genealogii.

## Białko

Pytanie:

```text
Jaka jest struktura białka hemoglobina?
```

jest syntaktycznie poprawne, ale semantycznie niepełne. Język zwraca `ROUTE` i wymaga m.in. sekwencji lub jednoznacznego rodzaju, zespołu konformerów, temperatury, pH, siły jonowej, metody i rozdzielczości obserwatora.

To jest celowe. Język może rozumieć pytanie, zanim istnieje wystarczający runtime do odpowiedzi.

## Warunek przejścia do pełnej warstwy białkowej

Potrzebne są kolejne source-locked adaptery:

```text
sequence → local backbone frames
local frames + environment → conformational fiber
fiber + observer → readback
readback + perturbation → update/back-action
```

Te adaptery nie mogą zmienić gramatyki `ASK / IN / THROUGH / GIVEN / REFINE / RETURN`.
