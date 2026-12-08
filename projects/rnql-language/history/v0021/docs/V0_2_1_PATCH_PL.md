# Co zmienia `v0.2.1`

## Przyczyna

Pierwszy pełny bieg odczytał wszystkie cztery korpusy, lecz zatrzymał się przed metrykami. Audyt v0.2 szukał tekstu `NEXT:UPOS:<target>` jako podciągu całej cechy. Dla krótkiego targetu `b` taki podciąg występował również w `NEXT:PROPN:bogusław`.

Raport zawierał 14 zgłoszeń, 10 unikalnych. Wszystkie zostały sklasyfikowane przed ponownym biegiem jako kolizje prefiksu. `scientific_metrics` w raporcie rodzica było `null`, więc poprawka nie została dobrana do wartości wyniku.

## Nowy audyt

Parser wydobywa pełne pole lematu:

```text
PREV:<UPOS>:<LEMMA>
NEXT:<UPOS>:<LEMMA>
IN:<REL>:HEAD=<LEMMA>:HEAD_UPOS=<UPOS>...
OUT:<REL>:CHILD=<LEMMA>:CHILD_UPOS=<UPOS>...
```

Dopiero potem wykonuje dokładne porównanie Unicode. Rzeczywisty przypadek `target == neighbour` nadal blokuje.

## Gdzie trafia mapa

Po pełnym biegu z `--output` powstaje automatycznie katalog:

```text
<stem-wyniku>_artifacts/
```

Dla komendy:

```powershell
rnql-dep run --data-dir .\data\external\ud-2.18 `
  --output .\reports\full_ud_2_18_results_v0_2_1.json
```

powstaje:

```text
reports/full_ud_2_18_results_v0_2_1_artifacts/
├── feature_prime_codebook.json
├── lexeme_profiles.jsonl.gz
├── anchor_orientation_diagnostics.json
└── artifact_manifest.json
```

Pełną mapą `cecha → pierwsza` jest `feature_prime_codebook.json`. `lexeme_profiles.jsonl.gz` zawiera profile słów dla `train`, `pdb_test` i `pud_holdout`. `anchor_orientation_diagnostics.json` zawiera kandydatów na aliasy, zawsze z granicą `ROUTE_ONLY`.

## Licencje

Profile leksykalne są danymi pochodnymi korpusów i dziedziczą obowiązki licencyjne PDB/PUD. Nie są automatycznie dołączane do paczki MIT. Pozostają lokalnym artefaktem pełnego biegu.
