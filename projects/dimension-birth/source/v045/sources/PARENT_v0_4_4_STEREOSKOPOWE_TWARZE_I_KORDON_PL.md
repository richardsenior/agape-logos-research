# Stereoskopowe twarze i kordon

## Co potwierdziła intuicja o przesunięciu fazowym

Ta sama funkcja widziana w dwóch przesuniętych chwilach nie dostarcza nowych bitów informacji, ale tworzy nową **geometrię obserwacji**.

```text
x(t−δ/2)    x(t+δ/2)
      \       /
       \     /
        H   V
         \ /
          γ
```

`H` widzi część wspólną. `V` widzi różnicę. Przy właściwym przesunięciu pojedynczy skalar rozwija się w pętlę fazową. Przy złym przesunięciu obie twarze stają się zależne i pętla zapada się do odcinka.

To jest podobne do widzenia stereoskopowego tylko strukturalnie. Nie są to dwa niezależne sensory ani dwa fizyczne pola.

## Dlaczego pętla składa się z dwóch komórek zero→zero

Kolejne zera o przeciwnych orientacjach dzielą sygnał na półfale. Zamknięty kordon potrzebuje powrotu do tej samej orientacji:

```text
port +  → półfala → port − → półfala → port +
```

Dlatego elementarny kordon zawiera dwie wcześniejsze komórki zero→zero. Pojedyncza półfala pozostaje legalną komórką, lecz nie jest jeszcze zamkniętą obręczą.

## Czy druga nić „ekranuje” pierwszą

W modelu druga nić nie ma niezależnej treści. Jest dokładnym odczytem pierwszej w odwrotnej orientacji:

```text
nić + : A C T G ...
nić − : reverse-complement(...)
```

Ekranowanie ma tu precyzyjne znaczenie:

- ruch do przodu i dokładny ruch odwrotny mogą skasować jawne przemieszczenie;
- zgodność obu odczytów potwierdza return;
- różnica pozostawia dług szwu.

Nie jest to claim biologiczny o helisie DNA.

## Dlaczego długość obręczy nie wystarcza

Długość `L` określa skalę fizyczną. Nie określa złożoności kształtu. W testach:

```text
sinus                       m*=3
trzecia harmoniczna         m*=6
siódma harmoniczna          m*=7
gładki prostokąt            m*=7
małe szybkie zaburzenie     m*=8
```

Te pętle można jednolicie przeskalować do tego samego obwodu, a ich `m*` pozostanie różne. Naturalna gęstość odczytu wynosi:

\[
\rho=2^{m^*}/L.
\]

Zatem obwód mówi, gdzie rozmieścić próbki, a krzywizna mówi, ile ich potrzeba.

## Co jest najbardziej pierwotnym obiektem

Nie litera. Nie hash. Nie nazwa.

```text
port
→ zamknięta trajektoria
→ krzywizna
→ minimalna warstwa odtworzenia
→ readback
```

Dopiero kompletny pakiet jest kandydatem na pamięć relacyjną.
