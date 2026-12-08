# Endogeniczne zaufanie relacyjne

## Nie jest cechą osoby ani węzła

Ledger jest indeksowany przez uporządkowaną parę:

\[
T_{i\leftarrow j}.
\]

Oznacza to, że status źródła \(j\) jest lokalny dla odbiorcy \(i\). Nie jest globalną reputacją i nie przechodzi na innych odbiorców.

## Nie jest deklarowane

Początkowy status każdego nowego źródła:

```text
UNKNOWN
```

Przejścia wynikają z późniejszych returnów:

```text
UNKNOWN     --nowe potwierdzenie--> PROVISIONAL
PROVISIONAL --q+p, niezależne sondy, nowość--> CERTIFIED
CERTIFIED   --sprzeczność źródła--> SUSPENDED
ANY         --naruszenie integralności--> QUARANTINED
```

## Zamrożona gramatyka

Endogeniczny jest wynik dla źródła. Sama reguła, że pełna orientacja wymaga `q/p`, jest zamrożonym kontraktem modelu. v0.25I nie wyprowadza jej z surowej dynamiki.

## Częstotliwość nie tworzy prawdy

Powtarzanie świadectw w jednym kierunku zwiększa liczbę wydarzeń, ale nie domyka orientacji. Dwa źródła dzielące tę samą ślepotę mogą wielokrotnie się zgadzać i nadal pozostać `PROVISIONAL`.

## Relay

Pośrednik potwierdza tylko ciągłość transportu przez atlas. Nie dziedziczy zaufania źródła i nie staje się zaufanym źródłem przez sam fakt relay.
