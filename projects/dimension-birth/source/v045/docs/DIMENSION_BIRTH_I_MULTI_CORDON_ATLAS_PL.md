# Narodziny wymiaru i atlas wielu kordonów

## Intuicja

Kordon v0.4.4 opisuje jedną zamkniętą falę. V0.4.5 pyta, czy kolejne fale są naprawdę kopiami jednego obiektu, czy ich kształt obraca się według drugiej, wolniejszej relacji.

```text
W₀  W₁  W₂  W₃  W₄ ...     baza pozioma
│   │   │   │   │
└── residual kształtu ───→   możliwy kordon pionowy
```

Jeżeli residual przechodzi po zamkniętej trajektorii, istnieje pamięć wyższego poziomu. Nie jest ona dopisana do pojedynczej komórki. Żyje w relacji pomiędzy kolejnymi komórkami.

## Kiedy rodzi się wymiar

Nowy wymiar nie jest synonimem dodatkowej cechy. Powstaje dopiero wtedy, gdy można wskazać nowy niezależny generator kolejności.

Praktycznie wymagamy:

```text
niepomijalny residual
+ para twarzy
+ zamknięty obrót
+ stabilność discovery
+ transfer holdout
+ przewaga nad permutacją
+ transport jednego kroku
+ cocycle dwóch kroków
+ niezależność od istniejącej kraty
```

Jeżeli któryś warunek nie jest identyfikowalny, wynik to `ROUTE`.

## Dlaczego harmoniczna nie jest wymiarem

Dla bazowej częstości `f` mogą pojawić się `2f`, `3f` albo `f₁−f₂`. Są nowymi kształtami, lecz nie nowymi niezależnymi swobodami. Można je wygenerować z istniejących relacji przez składanie.

Dlatego atlas rozdziela:

```text
niezależny moduł       → nowy wymiar
harmoniczna / mieszanie → dziecko w istniejącej sieci
```

To zapobiega sztucznemu wzrostowi wymiaru przez coraz bogatszy słownik.

## Przykład jednej ukrytej fazy

Dla:

\[
x(t)=\sin t+0.1\sin(\sqrt2t+0.3)
\]

bazowe komórki są wyznaczone głównie przez pierwszą fazę. Druga faza przesuwa się względem nich o:

\[
\sqrt2-1\approx0.41421356
\]

cyklu na komórkę. Probe odzyskał `0.41419444`, przeniósł model na holdout i rozpoznał późniejszą częstość około `0.17154` jako drugą harmoniczną modulo 1, bez kolejnego narodzenia.

## Przykład dwóch ukrytych faz

Jedna funkcja zawierająca trzy niewspółmierne fazy dała dwa niezależne moduły:

```text
~ 2−√3
~ √2−1
```

oraz dziecko mieszane odpowiadające ich różnicy. Wymiar atlasu wyniósł 3, a nie 4.

## Wiele obserwacji

Każda dodatkowa zmienna dostarcza kolejną twarz descriptoru tej samej komórki bazowej.

- Dwie obserwacje tej samej fazy: brak wzrostu rangi.
- Dwie obserwacje niezależnych faz: jedna nowa relacja.
- Trzy obserwacje niezależnych faz: dwie nowe relacje.

To ważne: liczba kanałów nie jest automatycznie wymiarem. Wymiar wynika z liczby niezależnych kordonów, które przechodzą transport.

## ROUTE jako mechanizm uczciwości

V0.4.5 odmawia narodzin wymiaru przy:

- chirpie bez stabilnej pionowej częstości;
- szumie, który nie przewyższa nulli porządku;
- zerach nieobecnych lub zbyt krótkiej obserwacji;
- racjonalnym arkuszu przy granicy aliasowania;
- czterech fazach zmieszanych w jednej funkcji, których obecna para twarzy nie rozdziela stabilnie.

Ostatni przypadek jest szczególnie wartościowy. Nie dowodzi, że wymiaru nie ma. Dowodzi, że aktualny odczyt nie potrafi go kanonicznie zidentyfikować.

## Czym atlas jeszcze nie jest

Nie jest to:

- dowód torusa w danych;
- ogólny estymator wymiaru rozmaitości;
- algorytm diagnostyczny;
- model kwantowy;
- model biologicznego DNA;
- wynik dla ECG.

Jest to wykonywalny test następującej zasady:

> residual może zostać uznany za nowy wymiar tylko wtedy, gdy sam staje się relacją z pamięcią, transportem i niezależnym generatorem.
