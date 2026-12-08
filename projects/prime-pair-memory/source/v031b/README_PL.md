# MRK RH v0.31B — Brun, pochodna i dokładny port wewnętrzny

Pakiet bada hipotezę, że warstwa liczb pierwszych bliźniaczych stanowi zwarte, skończone-masowo łoże, natomiast zawartość między bramami może zostać przeniesiona jako podpisane echo do następnej warstwy.

Najważniejszym wynikiem jest dokładne rozpoznanie portu:

\[
E_+=\xi+\xi',\qquad E_-=\xi-\xi',\qquad
\Theta_\xi=E_-/E_+.
\]

Znane kryterium matematyczne mówi, że RH jest równoważna temu, iż \(\Theta_\xi\) jest meromorficzną funkcją wewnętrzną w górnej półpłaszczyźnie. Bramka wykazuje więc, że brakującym warunkiem nie jest sama zwartość ani samo odbicie, lecz pasywność i minimalność realizacji.

## Uruchomienie

```bash
python run_gate.py
pytest -q
python verify_package.py
```

Pełne omówienie znajduje się w `REPORT_PL.md`, a status maszynowy w `results/FINAL_STATUS.json`.

## Najważniejsze pliki

- `results/BRUN_LOG_BED_DERIVATIVE_ENERGY.csv` — rozdzielenie zwartego łoża i energii generatora;
- `results/XI_TWIN_PORT_IDENTITY.json` — dokładne tożsamości \(\xi\pm\xi'\);
- `results/XI_INNER_GRID_SUMMARY.csv` — diagnostyka odbicia;
- `results/INTERGATE_HANDLE_SUMMARY.json` — pochodna uchwytu między bramami;
- `results/NAIVE_INTERGATE_PASSIVITY.json` — kontrtest prostej normalizacji;
- `results/TRACE_CLASS_SANDWICH.json` — test kanapki Bruna;
- `results/FINAL_STATUS.json` — werdykty PASS/NO-GO/OPEN.

```text
RH_PROVED = false
```
