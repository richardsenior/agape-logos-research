# Kontrakt poprawki `RNQL_DEPENDENCY_INDUCTION_v0.2.1`

## Zakres

Wersja `0.2.1` jest wąską poprawką po biegu `v0.2`, który zakończył się przed obliczeniem metryk. Nie zmienia profilu, miary, podziału danych, candidate pool, kotwic ani semantyki pierwszych.

## P1 — dokładna granica lematu

Audyt leakage musi najpierw sparsować kompletne pole sąsiedniego lematu, a następnie sprawdzić:

\[
\operatorname{neighbour\_lemma}=\operatorname{target\_lemma}.
\]

Dopasowanie prefiksu lub podciągu jest zabronione. W szczególności:

```text
b != bogusław
by != być
kto != ktoś
nie != niestety
światło != światłość
```

## P2 — prawdziwy leakage nadal blokuje

Cechy takie jak:

```text
NEXT:AUX:by
OUT:nmod:CHILD=echo:CHILD_UPOS=NOUN
```

w profilu odpowiednio `by::AUX` i `echo::NOUN` muszą dawać `BLOCK`.

## P3 — brak zmiany eksperymentu

Zamrożone pozostają:

- PDB train + dev jako trening;
- PDB test jako test wewnątrzkorpusowy;
- PUD test jako holdout międzykorpusowy;
- cztery kanały profilu;
- dokładne histogram intersection;
- remisy i pokrycie;
- brak progu akceptacji;
- zakaz promocji aliasu na podstawie samego korpusu.

## P4 — trwałe artefakty

Pełny bieg z katalogiem artefaktów musi atomowo zapisać:

```text
feature_prime_codebook.json
lexeme_profiles.jsonl.gz
anchor_orientation_diagnostics.json
artifact_manifest.json
```

`lexeme_profiles.jsonl.gz` zawiera oznaczenie splitu i wszystkie cztery kanały. Strumień gzip ma `mtime=0`, więc dwa identyczne eksporty są bajtowo identyczne.

## P5 — integralność

Kod poprawki, testy, narzędzia i niniejszy kontrakt są objęte `PATCH_SEAL.json`. Pełny rerun jest porównywalny tylko dla czterech hashy źródłowych zapisanych w `PATCH_PROTOCOL_v0_2_1.json`.

## P6 — granica wyniku

`PASS` pełnego biegu oznacza wykonanie zapieczętowanego protokołu i przejście bramek integralności. Nie oznacza automatycznie indukcji znaczeń, naturalnej semantyki liczb pierwszych ani potwierdzenia ontologii fizycznej.
