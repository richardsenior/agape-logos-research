# MRK BOUNDARY-ONLY ACTIVE MEMORY TOMOGRAPH v0.29I

Bramka kontynuuje `MRK GLOBAL BRAID MODE TOMOGRAPH v0.29H` i usuwa jego największe ułatwienie: ewaluator nie otrzymuje ukrytych macierzy \(B\) ani \(H/R\).

## Uruchomienie

```bash
python run_gate.py
python seal_package.py
python verify_package.py
```

Pełny przebieg:

1. zamraża `tomograph_core.py`, `boundary_oracle.py` i `evaluate_blind_challenge.py`;
2. wyprowadza z ich hasha ziarno prywatnego wyzwania;
3. generuje 28 anonimowych realizacji;
4. wydaje jedynie odpowiedzi brzegowe;
5. zapisuje committed prognozy;
6. wykonuje unblind;
7. uruchamia audyty dodatkowe;
8. odtwarza audyty, certyfikaty maszynowe i sześć figur wynikowych;
9. zachowuje zamrożony raport oraz dwa schematy syntetyczne;
10. tworzy manifest SHA-256 i weryfikuje pakiet.

## Główne pliki

- `REPORT_PL.md` — pełna analiza;
- `RESULTS_AT_A_GLANCE_PL.md` — skrót;
- `tomograph_core.py` — algorytmy sond, Hankela i pokrycia interwencyjnego;
- `boundary_oracle.py` — jedyny komponent czytający prywatny payload;
- `evaluate_blind_challenge.py` — zamrożony ewaluator;
- `results/PREDICTIONS.json` — prognozy przed unblind;
- `results/UNBLIND_SCORE.json` — wynik ślepy;
- `results/WORLD_MEMORY_ORDERS.csv` — rzędy pamięci po skalach;
- `results/INTERVENTION_CERTIFICATES.json` — minimalne zestawy interwencji;
- `results/ROLE_MEMORY_ABLATION.csv` — utrata informacji po zwinięciu wspólności lub różnicy;
- `results/OBSERVATIONAL_EQUIVALENCE_CERTIFICATE.json` — dokładne no-go identyfikowalności;
- `results/KEY_EQUATIONS.md` — formalny rdzeń;
- `results/PROOF_LEDGER.csv` — rejestr PASS / NO-GO / OPEN.

## Ważna uwaga metodologiczna

Ukrycie \(B,H\) jest proceduralne, nie kryptograficzne. Dla odtwarzalności prywatny payload pozostaje w końcowym pakiecie, ale zamrożony ewaluator nie odczytuje go bezpośrednio. W prawdziwym teście zewnętrznym oracle powinno działać na osobnej maszynie albo zostać ujawnione dopiero po committed prognozie.

Główne wyzwanie jest liniowe, stacjonarne i syntetyczne. Wynik certyfikuje metodę identyfikacji, nie prawo natury ani RH.
