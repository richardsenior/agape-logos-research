# MRK RAW STREAM RELATIONAL BED GATE v0.29E

Bramka bada, czy relację, kod `3×4`, pętlę oraz włókno można odzyskać z zaszumionych strumieni przejść bez podawania gotowego grafu i biblioteki transformacji.

## Uruchomienie committed ewaluatora

```bash
python evaluate_blind_challenge.py \
  --challenge public/CHALLENGE.json \
  --output protocol/PREDICTIONS_RERUN.json
```

Plik powinien być semantycznie identyczny z `results/PREDICTIONS.json`.

## Pełna reprodukcja wyników

```bash
bash REPRODUCE_COMMITTED.sh
```

## Struktura

- `src/core.py` — zamrożony rdzeń ewaluatora;
- `public/` — anonimowe strumienie i commitment prawdy;
- `private/TRUTH.json` — prawda otwarta dopiero po committed prognozach;
- `results/` — prognozy, wynik ślepy, audyty i certyfikaty;
- `figures/` — diagramy i granice odporności;
- `FROZEN_EXTERNAL_BRANCHES.md` — gałęzie `6k±1` i cząstek świadomie wyłączone z testu.

## Ważna granica

To jest syntetyczny test dyskretnych, skończonych stanów. Nie odkrywa jeszcze stanów z ciągłego sygnału, nie ustala sam liczby portów i nie jest dowodem biologicznego pochodzenia kodu genetycznego.
