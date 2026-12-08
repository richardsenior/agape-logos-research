# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

Bramka bada, czy z wieloskalowych odpowiedzi brzegowych można odkryć nieznane pary portów, ich role wspólne/różnicowe, dwie większe rodziny, minimalną pamięć publiczną, relację pochodną oraz ciągłość tożsamości podczas wzrostu.

## Uruchomienie

```bash
python run_gate.py
python verify_package.py
```

## Najważniejsze pliki

- `REPORT_PL.md` — pełny raport;
- `RESULTS_AT_A_GLANCE_PL.md` — skrót;
- `data/PUBLIC_METADATA.json` — publiczny kontrakt;
- `boundary_oracle.py` — interfejs odpowiedzi brzegowych;
- `evaluate_blind_challenge.py` — zamrożony tomograf;
- `results/PREDICTIONS.json` — committed prognozy;
- `results/UNBLIND_SCORE.json` — wynik;
- `results/ROBUSTNESS_AUDIT.csv` — odporność;
- `results/DOMAIN_CASCADE_SUMMARY.csv` — kaskada domen;
- `results/HIERARCHY_INTERVENTION_TRACE.csv` — aktywne `105→15→3→1`;
- `results/IDENTITY_CONTINUITY_CERTIFICATES.csv` — ciągłość tożsamości;
- `results/PROOF_LEDGER.csv` — PASS / NO-GO / OPEN.

## Granica

To benchmark syntetyczny dla liniowych układów brzegowych. Nie jest dowodem RH, teorią świadomości ani potwierdzeniem fizycznym MRK.
