# MRK RAW STREAM RELATIONAL BED GATE v0.29E — wyniki w skrócie

## Werdykt

```text
PASS_PROCEDURAL_BLIND_RAW_STREAM_GATE
PASS_RELATION_DISCOVERY_WITHOUT_EDGE_LIST
PASS_LOOP_DISCOVERY_WITHOUT_CANDIDATE_TRANSFORMS
PASS_RELATIONAL_BED_EMERGENCE
REOPEN_CONTINUOUS_STATE_AND_PORT_DISCOVERY
```

W zamrożonym teście proceduralnie ślepym:

- 24/24 anonimowych światów sklasyfikowano dokładnie;
- trafność pięciu osi oceny: 100%;
- fałszywie awansowane narodziny osi: 0;
- odzyskano faktoryzacje `3×4`, `2×8`, `6×2` i `4×3`;
- dwa 64-stanowe kontrolne światy regularne nie zostały pomylone z kodem;
- w 11 światach pętla została odzyskana z surowych trajektorii i samodzielnie rozłożona jako

\[
K=H^3,\qquad R=H^4,\qquad H=KR=RK,\qquad H^6=I.
\]

We wszystkich 11 przypadkach otrzymano 12 orbit.

## Co usunięto z wejścia

Publiczne światy nie zawierały:

- liczby stanów;
- listy krawędzi ani gotowej relacji;
- parametrów `d` i `q`;
- typów sesji;
- kandydatów transformacji;
- obserwowanej permutacji pętli;
- etykiet cocyklu na krawędziach.

Wejściem były wyłącznie sesje z nieprzezroczystymi identyfikatorami stanów i opcjonalnym bitem włókna.

## Łoże relacyjne

Kod nie został przyjęty od razu po zobaczeniu częściowego wzorca. W audycie 24 niezależnych światów pełny certyfikat pojawiał się po raz pierwszy przy budżecie:

- minimum: 1280 obserwacji na sesję;
- mediana: 1792;
- maksimum: 3072;
- brak niezamkniętych przypadków przy 5000 obserwacji.

Odsetek pełnych domknięć:

| obserwacje/sesję | domknięcie |
|---:|---:|
| 1024 | 0% |
| 1280 | 4,2% |
| 1536 | 50% |
| 2048 | 87,5% |
| 3072 | 100% |

Te liczby opisują wyłącznie ten benchmark. Nie są stałymi MRK.

## Kontekst ma okno, nie tylko objętość

Dla prawdopodobieństwa przejścia między orbitami:

- `0`: brak dowodu pętli;
- `0,01`: 16,7% pełnych certyfikatów;
- `0,02`: 83,3%;
- `0,05–0,18`: 100%;
- `0,30`: ponownie 0%, ponieważ koherencja transformacji została zniszczona.

Łoże wymaga więc jednocześnie różnorodności i zachowania tożsamości.

## Odporność

- błędne etykiety stanu: 100% do 10%; przy 12% bezpieczne ponowne otwarcie;
- losowe skoki w strumieniu relacji: 100% do 10%, 91,7% przy 18–25%;
- szum bitu włókna: 100% do 15%, 75% przy 20%, przy 25% `NO_STABLE_COCYCLE`;
- w strefie awarii nie pojawiły się fałszywe osie.

## Najważniejsza interpretacja

\[
\boxed{
\text{kod pojawia się, gdy relacja ma dość kontekstu, aby rozdzielić role,}
\atop
\text{a zarazem dość koherencji, aby pełna pętla zachowała tożsamość.}
}
\]

Ślad pętli może być widoczny wcześniej, lecz bez domkniętego łoża pozostaje niezakotwiczonym sygnałem i nie wolno go awansować.
