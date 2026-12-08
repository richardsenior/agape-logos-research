# Claim ledger — RelationalDimensionBirthAtlas v0.4.5-dev

| Obszar | Status | Zakres |
|---|---|---|
| Integralność źródeł | PASS | genealogy i manifest hashują lokalne artefakty |
| Software validation | PASS | 15 testów jednostkowych |
| Niezależny audyt matematyczny | PASS | 10 tożsamości i kontroli niezależnych od głównego pipeline |
| Synthetic witness | PASS | 23/23 zamrożone kontrole |
| Synthetic stress | PASS | 17/17 oczekiwanych zachowań |
| Jedna faza bez narodzin | PASS — synthetic | sinus i harmoniczne jednej fazy |
| Jedna ukryta niewspółmierna faza | PASS — synthetic | jeden niezależny kordon pionowy |
| Dwie ukryte niewspółmierne fazy | PASS — synthetic | dwa niezależne kordony |
| Wiele obserwacji | PASS — synthetic | wspólna faza nie zwiększa rangi; niezależne fazy zwiększają |
| Harmoniczne jako dzieci | PASS — synthetic | ograniczona krata całkowitoliczbowa |
| Chirp / szum / brak zer | ROUTE | brak kanonicznego wymiaru |
| Cztery fazy w jednej funkcji | ROUTE | aktualny odczyt nie identyfikuje atlasu |
| Matematyczna minimalność | NOT PROVEN | brak twierdzenia o minimalności konstrukcji |
| Ogólny wymiar rozmaitości | BLOCK | nie wynika z testów syntetycznych |
| Realny sygnał | NOT RUN | brak wyniku empirycznego |
| Semantyczny token | NOT DEFINED | certyfikat relacji nie jest nazwą klasy |
| DNA biology | BLOCK | tylko genealogia/readback metaphor |
| Quantum claim | BLOCK | brak modelu kwantowego |
| RH claim | BLOCK | brak przeniesienia wyniku na hipotezę Riemanna |
| Clinical claim | BLOCK | brak danych klinicznych i ewaluacji |

## Reguła interpretacji

```text
PASS  — wymagane artefakty i bramki przechodzą w deklarowanym zakresie
ROUTE — relacja nie jest identyfikowalna lub wymaga nowej wersji/warstwy
BLOCK — claim wykracza poza dostępne dowody albo narusza granicę badania
```
