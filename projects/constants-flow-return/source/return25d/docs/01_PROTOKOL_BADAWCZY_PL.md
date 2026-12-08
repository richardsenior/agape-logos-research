# Protokół badawczy v0.25D

## Pytanie

Czy kilka sprzężonych obręczy może samodzielnie wygenerować surowy residual relacyjny, z którego observer wyznaczy rząd pamięci przyszłości bez podania gotowej macierzy przejścia?

## Zamrożone wejście

Konfiguracja zawiera wyłącznie:

- liczbę obręczy;
- listę lokalnych krawędzi i wymiernych sił;
- porty będące liniowymi kombinacjami różnic `q` lub `p`;
- horyzonty treningowe i holdout;
- poziomy refinowania i kroki próbkowania.

Nie zawiera macierzy przejścia, macierzy obserwacji, oczekiwanych rang ani stałych docelowych.

## Prymityw powrotu

Nagie ćwierćdomknięcie jest generowane przez:

\[
J=Q(-1)P(1)Q(-1),\qquad J^4=I.
\]

Sprzężenie krawędziowe działa jako symplektyczny impuls różnicy. Cztery ćwiartki tworzą jeden pełny winding i jeden krok relacyjnego zegara.

## Kryterium certyfikacji

1. dokładny rząd mapy przyszłości musi osiągnąć plateau na treningu;
2. baza treningowa musi dokładnie odtwarzać holdout;
3. rząd holdoutu nie może wzrosnąć;
4. przestrzeń predykcyjna musi być domknięta przez przetransportowany operator `J`;
5. dopiero wtedy definiowany jest rząd modułu carry;
6. zależności port–źródło określają architekturę równoległą, scaloną lub ilorazową.
