# Gramatyka nieliniowa - odkrywanie i składanie reguł

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Obiecujący mechanizm syntezy i sprawdzania zgodności lokalnych reguł, ale znany błąd kompozycji jest obowiązkową bramką przed silniejszą publikacją.

## Wartość naukowa

Projekt daje konkretną operacjonalizację budowania metajęzyka: reguły są wykonywalne, mają pochodzenie, można badać ich odwracanie oraz zgodność lokalnych reprezentacji. Pozytywny wynik na niezależnych punktach jest bardziej informacyjny niż zgodność wyłącznie na danych wyboru. Wartość ogranicza jednak niepoprawne ogólne składanie; bez naprawy nie należy przedstawiać biblioteki jako poprawnie zrealizowanego operadu. To kandydat do rozwoju metodologicznego, nie gotowe ogólne twierdzenie o gramatyce.

## Podstawa oceny

Ponownie wykonano syntezę współczynnika 3/7: 8 przykładów uczących, 2 walidacyjne, 12 nietkniętych przez wybór punktów. Uzyskano 12/12 prognoz i odwróceń. Ponownie odtworzono 6 błędów w 18 kontrolach złożenia. Osobna kontrola lokalne/globalne uzyskała 13/13 bramek i 4/4 ilustracje algebraiczne.

## Ograniczenia

Dokładne dane wymierne i ograniczona klasa rzadkich wielomianów. Błąd pierwszego slotu kompozycji pozostaje. PRIMITIVE_BORN oznacza brak wyjaśnienia przy danym budżecie. Źródłowy holdout_pairs służy wyborowi; tylko dodatkowe punkty audytu są nietkniętym testem. Sklejenie dotyczy skończonych zdarzeń i przygotowanych nakładań.

## Następny test

Naprawić wszystkie sloty składania, sprawdzić tożsamość i łączność na generowanych przykładach, a następnie ocenić na nowych danych z szumem przewidywanie oraz odmowę sklejenia przy konflikcie.

## Ponownie wykonane kontrole

- `python reproduce.py` — PASS audytu: 12/12 prognoz i odwróceń oraz oczekiwane 6/18 niepoprawnych kompozycji.
- `python independent_local_global.py` — PASS: 13/13 bramek sklejenia i 4/4 ilustracje ograniczeń zwykłej sumy.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełnych historycznych RUN_GATE.py i RUN_TESTS.py nie wykonano ponownie; dodatni wynik dawnego gate nie unieważnia kontrprzykładu kompozycji.

## Materiały źródłowe

- [projects/nonlinear-grammar/README.md](README.md)
- [projects/nonlinear-grammar/audit/checks.py](audit/checks.py)
- [projects/nonlinear-grammar/source/v025l/mrk_core/operadic_grammar.py](source/v025l/mrk_core/operadic_grammar.py)
- [projects/nonlinear-grammar/independent_local_global.py](independent_local_global.py)
- [projects/nonlinear-grammar/LOCAL_GLOBAL_PL.md](LOCAL_GLOBAL_PL.md)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
