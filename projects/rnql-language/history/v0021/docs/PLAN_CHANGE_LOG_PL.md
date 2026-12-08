# Rejestr zmian planu

## Zmiana przed wejściem pełnych danych UD 2.18

Pierwszy szkic nazywał Polish PUD „niezależnym holdoutem”. To sformułowanie było zbyt silne. Oficjalny opis PUD mówi, że anotacje morfosyntaktyczne zostały najpierw przewidziane przez COMBO trenowane na Polish Dependency Bank 2.0, następnie ręcznie poprawione i przekonwertowane tą samą procedurą co PDB-UD.

Plan poprawiono przed wejściem pełnych bajtów korpusów do runtime’u:

- PUD jest `CROSS_CORPUS_HOLDOUT`;
- nie jest `ANNOTATION_PIPELINE_INDEPENDENT_HOLDOUT`;
- wynik może badać transfer profili między zbiorami tekstów, ale nie pełną niezależność od PDB;
- przyszła mocniejsza kontrola powinna użyć polskiego treebanku o innej genealogii anotacji lub ręcznie zamrożonego korpusu pytań domenowych.

Po tej korekcie ponownie obliczono lokalną pieczęć `PREREGISTRATION_SEAL.json`. Pełne pliki PDB/PUD nadal nie były obecne.

## v0.2.1 — narrow corrective patch

Trigger: pierwszy pełny bieg zakończył się `TARGET_LEMMA_LEAKAGE_DETECTED` przy `scientific_metrics = null`.

Dozwolone zmiany zostały ograniczone do parsera granic audytu, testów regresyjnych, trwałego eksportu artefaktów, CLI, wersjonowania i integralności wydania. Metryka, profile, split, candidate pool, kotwice i semantyka operatorów nie zostały zmienione.
