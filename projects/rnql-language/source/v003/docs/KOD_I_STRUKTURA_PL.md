# Kod i struktura

```text
src/rnql_grounded_operator_induction/
├── model.py             niezmienne typy D/T/C/W
├── registry.py          formalni operatorzy i reguły sensu
├── evidence_builder.py  dokładne wyniki z artefaktu v0.2.1
├── dependency_lane.py   tor D
├── type_lane.py         tor T
├── contrast_lane.py     tor C
├── witnesses.py         tor W
├── gate.py              decyzja promocji
├── book_bridge.py       kontrolowany English ↔ RelationalFrame
├── semantic_codec.py    rama ↔ włókno eksperymentów świata
├── kernel_bridge.py     wiele kolejności dowodu → jeden token
├── report.py            raport kanoniczny
└── cli.py               `rnql-ground`
```

## Granice

`relational_kernel`, `relational_native_query_language` oraz `rnql_dependency_induction` są kopiami rodzica v0.2.1 i są objęte byte-lockiem.

Pełny `lexeme_profiles.jsonl.gz` nie jest dołączony. `evidence_builder.py` potrafi go odczytać z zewnętrznego ZIP-a i odtworzyć `DEPENDENCY_EVIDENCE.json`.

## Brak ukrytych parametrów

Kod normatywny używa całkowitych liczników i `Fraction`. Nie ma uczonych wag ani progu awansu. Tor `D` opiera się na ścisłej dominacji zadeklarowanych kontrastów.
