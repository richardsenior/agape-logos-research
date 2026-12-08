# Metodyka i granice

## Co jest target-free

Przed odślepieniem holdoutu learner wyprowadza:

- granicę osi/diagonal z jedynej największej luki ratio;
- signed curvature words;
- lokalne sekcje zerowe i ich marginesy;
- nuisance radius z powtórnych odczytów wewnątrz pętli;
- iloraz 54 stanów;
- coarse action maps;
- return periods;
- split 3/12 jednej relacji;
- atlas o rzędach 3,4,5;
- sześć brakujących współrzędnych;
- kontekstową regułę działania;
- minimalny exact observer order 2.

Dopiero później używana jest ukryta prawda do oceny zgodności.

## Co jest zaprojektowane

- trzy motywy krzywizny;
- unikalny lokalny peak energii każdego epizodu;
- strict gap nuisance/world-change;
- finite commuting atlas;
- observer chart mieszczący się w klasie pairwise;
- deterministic bounded noise;
- pełne return witnesses potrzebne do splitu.

Dlatego wynik należy czytać jako proof-of-mechanism.

## Najważniejszy wynik negatywny

Jedna powierzchniowa klasa ruchu ma returny 3 i 12. Wymuszenie jednego nierozszczepionego tokenu daje `BLOCK`. To pokazuje, że geometria samego śladu nie wystarcza do określenia działania — potrzebny jest stan świata i przewidywanie przyszłości.

## Najważniejszy wynik pozytywny

Po rozszczepieniu reguła jest prosta i wyprowadzona z atlasu:

```text
context axis level 0,1   → delta (1,0,0), return 3
context axis level 2,3,4 → delta (1,1,0), return 12
```

W holdoucie przewidziano wszystkie 71 przejść, wszystkie 142 endpointy, wszystkie 8 wariantów kontekstowych oraz wszystkie sześć niewidzianych centrów.
