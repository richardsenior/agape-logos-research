# Mapa twierdzeń i granic — MRK v0.24B

| ID | Status | Treść | Wynik |
|---|---|---|---|
| T24B‑01 | EXHAUSTIVE | Dokładne nieprzezroczyste przemapowanie D4 zachowuje zakorzenioną bisymulację. | PROVED |
| T24B‑02 | EXHAUSTIVE | Jedna zmieniona krawędź może zniszczyć bisymulację przy niezmienionej liczbie klas minimalnych. | PROVED BY COUNTEREXAMPLE |
| T24B‑03 | FORMAL | Identyczny szkielet wymuszony przez kompilator nie jest dowodem wspólnego mechanizmu. | CLAIM BOUNDARY |
| T24B‑04 | MEASURED | Operator EEG przechodzi kontrolę development. | SUPPORTED |
| T24B‑05 | MEASURED | Operator EEG jest stabilny na chronologicznym holdoucie. | NOT SUPPORTED |
| T24B‑06 | MEASURED | Operator EEG przenosi się na białka. | REJECTED: STABLE MISMATCH |
| T24B‑07 | PROJECT_DERIVED | Operator EEG przenosi się na wodę ponad null bezwładności. | NOT SUPPORTED |
| T24B‑08 | OPEN | Istnieje wspólny operator fizyczny wszystkich filarów. | NOT CERTIFIED |

## No‑go 1 — kardynalność

Równa liczba stanów minimalnych nie implikuje bisymulacji.

## No‑go 2 — podobieństwo bez specyficzności

Mała dywergencja macierzy przejść nie wystarcza, jeśli prostszy null bezwładności ma niższy log‑loss.

## No‑go 3 — schema → fizyka

Wspólny typ portu i ten sam interpreter nie implikują wspólnego operatora.

## No‑go 4 — wynik ujemny → brak wszelkiej wspólności

Odrzucenie konkretnego operatora Markowa nie dowodzi braku głębszej wspólnej struktury. Ogranicza wyłącznie zamrożoną reprezentację i metrykę.
