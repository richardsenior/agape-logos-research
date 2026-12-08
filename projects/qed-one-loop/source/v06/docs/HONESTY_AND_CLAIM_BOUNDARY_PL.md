# Uczciwość i granica twierdzeń

## Co nie zostało dopasowane

- DNA nie zawiera współczynników `τ_i`, residuali Warda, targetów holdoutu ani zwycięskiej rodziny współrzędnych.
- Definicje ram i predyktora zostały zahaszowane przed wygenerowaniem targetów QED.
- Izolowany workspace blind nie zawierał katalogu `evaluation/`.
- Audyt zanotował `0` odczytów targetów i `0` prób sieciowych.
- Po unblindzie nie zmieniono kolejności bloków zer ani modelu predykcyjnego.
- Cztery nieudane hipotezy zachowano jako `FAIL`.

Freeze record:

```text
frame config: 55ebbd98b93c7365815013ec9e367e535cdba58498af304f3b72cbbf418cd707
predictor:    120c0751ca7414eed4244d1f0fe5eb6de5bb1fff5cafae74842bde2512f2377f
QED provider: 0cea70aaeb1d8e559221ef576fd7b1c9fe32188aaf796dc214fd084bd403054f
zero source:  7e35455d25e70f0a6831747f052107aa2acf3d57e8016fba4878915a87b6feac
```

## Co jest zasiane

- algebra Diraca i symetria U(1);
- postać jednopętlowych diagramów QED;
- kowariantny kernel fotonowy;
- regulator Pauli–Villarsa i masa fotonu;
- konstrukcja Ball–Chiu;
- osiem tensorów poprzecznych;
- prime rotor używany do ram ζ;
- wybór, że sześć zespolonych częstotliwości daje dwanaście realnych współrzędnych.

## Co jest obliczone

- self-energy i vertex z kwadratury 4D;
- Ward na poziomie korekcji i pełnego vertexu;
- renormalizowany MOM readback `Z1=Z2`;
- osiem współczynników poprzecznych;
- zbieżność regulatora i kwadratury;
- rangi mapy tensor→kotwice;
- 64 ślady QED dla holdoutu;
- predykcje wszystkich rodzin i 512 kontroli permutacyjnych.

## Czego nie wolno twierdzić

Nie wolno twierdzić, że wyprowadzono QED z zer ζ, że zera 37–84 są prawami kolejnych warstw, że osiem tensorów poprzecznych jest dokładnie ośmioma pamięciami Hodge’a, że usunięto regulatory do granicy continuum ani że holdout był niezależnym eksperymentem zewnętrznego zespołu.

## Najmocniejsze dozwolone twierdzenie

> Jawny, regulowany integral jednopętlowy odtwarza spójny podział Warda na część podłużną i osiem tensorów poprzecznych. W czterokotwicowym chartcie Diraca te osiem kierunków rozdziela się na jeden tryb diagonalnego łoża i siedem kierunków transferu. Zewnętrzne bloki zer ζ są pełnorankowymi współrzędnymi i mogą zwiększać redundancję readbacku, lecz w tym zamrożonym holdoucie nie przewidują przypisania warstwa→reguła.
