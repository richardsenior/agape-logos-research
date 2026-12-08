# Zakres selekcji

To selekcja na podstawie kolejnych audytów archiwum do 16 listopada 2026,
uzupełniona o kontrolę pakowania i wątek lokalne–globalne. Nie jest spisem
wszystkich plików archiwum ani deklaracją, że każdy możliwy projekt został
wyczerpująco zbadany. Wybrano wszystkie dodatnio ocenione linie z tych audytów,
dla których udało się przygotować konkretny, opisany pakiet kodu i dowodów.

## Włączone linie

| Rodzina | Pakiety |
| --- | --- |
| Pamięć, histereza, stałe | `genesis-memory`, `constants-flow-return`, `hysteresis-decoder` |
| Identyfikacja dynamiki i wymiaru | `measured-dynamics`, `dimension-birth` |
| Wspólny język i uczenie reguł | `ril-compiler`, `nonlinear-grammar`, `rnql-language`, `rnql-developmental` |
| Relacje, przekroje i odpowiedź brzegowa | `relational-streams`, `boundary-memory-tomograph`, `global-cell-gluing` |
| Arytmetyka | `prime-pair-memory` |
| Wybrane benchmarki fizyczne | `atomic-multiview`, `molecular-shape-transfer`, `qed-one-loop` |

Nie są to szesnaście potwierdzonych odkryć. Część stanowi metodę lub narzędzie,
część ograniczony prototyp, a część benchmark wyjaśniający, czego dany argument
nie dowodzi. Rejestr twierdzeń i granic znajduje się przy każdym projekcie.

## Dlaczego nie kopiowano wszystkich poprzednich wersji

Kolekcja zachowuje reprezentatywny rdzeń i konieczne zależności. Pełne archiwum
rodziców, lokalne środowiska Python, cache, zdublowane paczki i prywatne
transkrypcje nie są potrzebne do GitHub. Jeżeli poprzednia wersja stanowi
istotny eksperyment lub jest wymagana przez runner, pozostaje w źródłach.

Przykład: rdzeń lokalnego sklejenia 25K jest identyczny z rdzeniem zawartym
w 25L. Wydanie zawiera jedną kopię w `nonlinear-grammar`, ale osobną notatkę,
test i źródło 25K. Tak zachowano oba wyniki bez udawania dwóch niezależnych kodów.

## Poza główną selekcją tego wydania

- Starsze H1/H1Q i interfejsy: sam fit lub GUI nie wystarczyły do wybrania
  kolejnego, mocniejszego wyniku naukowego względem już zachowanych benchmarków.
- Białka 26I i niezweryfikowane transfery EEG/ECG: nie dopisano sukcesu tam,
  gdzie brakowało odpowiedniego wejścia, niezależnego testu lub mocnego baseline.
- GLOBAL_RELATION_OBJECT / GLOBAL_SECTION_LIFT: zachowano publiczny opis
  historycznego tropu w [LOCAL_GLOBAL.md](LOCAL_GLOBAL.md), ale nie uzyskano
  kompletnej minimalnej reprodukcji. Bardzo mały błąd roundtripu z zachowanym
  residualem nie jest tym samym co błąd przewidywania nieznanej struktury.
- K106/K116 i same ontologie: zestawienia skonstruowanych przestrzeni lub
  zgodność kodowania syntetycznych wierszy nie były niezależnym dowodem nowego
  prawa fizycznego lub semantycznego.

Brak w tym wydaniu nie przesądza, że praca nie ma wartości. Powodem może być
brak kodu, danych lub jeszcze nierozstrzygnięty test. Mechanizm `incoming/`
pozwala później dołączyć poprawioną, lepiej udokumentowaną wersję.

## Co zmieniono przy pakowaniu

Dodano opisy, manifesty, przenośne punkty wejścia i odrębne kontrole audytowe.
Znane błędy rdzenia nie zostały po cichu naprawione. Zmiany techniczne i
wyłączenia plików są zapisane w `PROVENANCE.json`; oryginalne pliki zachowują
pochodzenie i istniejące licencje. Oryginalny manifest pełnego archiwum nie jest
automatycznie manifestem tego wybranego snapshotu.
