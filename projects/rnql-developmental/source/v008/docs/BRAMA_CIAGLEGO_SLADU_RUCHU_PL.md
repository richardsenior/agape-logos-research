# Bramka ciągłego śladu własnego ruchu

## Co zostało usunięte

W v0.7 każda interwencja miała stabilny opaque `action_id`. v0.8 usuwa to pole. Agent otrzymuje jeden strumień własnej trajektorii i obserwacji świata.

Ślad ruchu jest krzywą odcinkami liniową:

\[
u:[0,T]\to\mathbb R^2,
\]

próbkowaną w tickach. Różne wykonania tego samego gestu mają inne tempo, liczbę postojów i skalę. Ich wspólną częścią jest uporządkowane słowo stycznych.

## Algorytm

1. Znajdź jedyny najczęstszy punkt ruchu — spoczynek.
2. Wytnij maksymalne odejścia od spoczynku i powroty.
3. Zamień każde odejście na znormalizowane słowo kierunków.
4. Grupuj identyczne słowa, nie znając ich nazw.
5. Z efektu na świecie odkryj klasę zachowującą stan.
6. Z jej rozrzutu wyprowadź promień ilorazu obserwatora.
7. Zbuduj permutację stanów dla każdej klasy ruchu.
8. Sparuj gest z odwróconym śladem.
9. Sprawdź przemienność, komutatory i normalną postać działania.

## Dane świadka

```text
44 798 próbek
3 125 epizodów ruchu
5 klas gestów
625 stanów świata
```

Nowy holdout używa skali ruchu `3`, której nie było w treningu, oraz nowych postojów wzdłuż tej samej krzywej. Wszystkie 432 epizody zostały przypisane do właściwej klasy, a 54 końce złożonych słów przewidziano dokładnie.

## Co nadal jest podporą

- istnieje jeden wyróżniony punkt spoczynku;
- pozycja motoryczna jest dwuwymiarowa i bezszumowa;
- działanie świata następuje przy returnie do spoczynku;
- każda pierwotna krawędź stanu jest widziana w treningu;
- świat jest skończony i deterministyczny.

Następna bramka powinna usunąć wspólny spoczynek i segmentować ruch przez lokalną dynamikę, nie przez return do jednego punktu.
