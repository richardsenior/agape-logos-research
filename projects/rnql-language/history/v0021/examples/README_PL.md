# Przykłady uruchomienia

## Stan wydania bez zewnętrznych korpusów

```bash
rnql-dep release-report
rnql-dep synthetic
```

Pierwsza komenda zwraca `BLOCK` dla pełnego eksperymentu i jednocześnie wykonuje wbudowane świadki. Druga uruchamia wyłącznie mechaniczny test syntetyczny.

## Pełny, zamrożony test UD 2.18

```bash
rnql-dep fetch --data-dir data/external/ud-2.18
rnql-dep preflight --data-dir data/external/ud-2.18
rnql-dep run --data-dir data/external/ud-2.18 --output reports/full_ud_2_18_results.json
```

Dla ręcznie dostarczonych plików zamiast `fetch`:

```bash
rnql-dep lock --data-dir data/external/ud-2.18
rnql-dep run --data-dir data/external/ud-2.18
```

`run` nie ruszy bez manifestu SHA-256 wszystkich czterech źródeł.

## Profil jednego słowa

```bash
rnql-dep profile \
  --input pl_pdb-ud-train.conllu \
  --lemma różnica \
  --upos NOUN
```

## Diagnostyka kotwic operatorów

```bash
rnql-dep anchors \
  --train pl_pdb-ud-train.conllu \
  --holdout pl_pud-ud-test.conllu \
  --channel structural
```

Wynik aliasu pozostaje `ROUTE`, nawet przy najwyższym podobieństwie. Do `PASS` potrzebny jest typ formalny i świadek domenowy.
