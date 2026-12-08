# Kod i struktura projektu

```text
src/relational_native_query_language/
├── model.py          niemutowalne QueryIR, odpowiedzi i profile słów
├── prime_math.py     liczby pierwsze, faktoryzacja i codebook korpusu
├── operators.py      typowane prymitywy i kompozycje
├── exact_graph.py    dokładny świadek P2/P3/Laplacjan/stabilizacja
├── corpus.py         loader 10k i skierowane statystyki kontekstowe
├── induction.py      beznadzorowane profile różnicy/pośredniczenia/pamięci
├── text_relations.py tekst → ledger + kolejność + graf relacji
├── sexpr.py          jednoznaczny parser języka kanonicznego
├── queries.py        S-expression → QueryIR
├── parser_pl.py      ścisły adapter kilku polskich szablonów
├── domain.py         source-locked wodór, GAS i granica białkowa
├── kernel_bridge.py  różne powierzchnie → jeden Token + różne Imprinty
├── runtime.py        PASS/ROUTE/BLOCK i wykonanie pytań
├── renderer_pl.py    deterministyczna odpowiedź po polsku
├── language.py       proste API `ask(...)`
├── report.py         wspólny raport świadków
├── cli.py            `rnql ask`, `rnql repl`, `rnql report`
└── data/
    ├── user_project_relations_10k.jsonl
    ├── user_project_relations_10k.manifest.json
    ├── formal_operator_registry.json
    ├── gas_witness.json
    └── hydrogen_frequency_witness.json
```

## Granica normatywna

`relational_kernel` pozostaje niezmieniony. Parser, statystyka tekstu i adaptery domenowe znajdują się poza nim. Do kernela przechodzi kanoniczny `QueryIR`, bez ukrytych embeddingów i bez prawdopodobieństwa udającego prawo fizyczne.

## Jak uruchomić

```bash
python -m venv .venv
. .venv/bin/activate
pip install .

rnql ask "Co znaczy 2 jako operator?"
rnql ask "Co znaczy 6 jako P3 po P2 na węzłach w przepływie gradientowym?"
rnql ask "Co znaczy 16?"
rnql ask "Jaka jest formuła peptydu GAS?"
rnql repl
```

Wyjście JSON:

```bash
rnql ask "Co znaczy 2?" --format json
```

## API

```python
from relational_native_query_language import ask
from relational_native_query_language.renderer_pl import render_answer

answer = ask(
    "Co znaczy 6 jako P3 po P2 na węzłach "
    "w przepływie gradientowym?"
)
print(render_answer(answer))
```
