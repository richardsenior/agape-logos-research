# RELATIONAL_QED_FULL_ONE_LOOP_TRANSVERSE_VERTEX_AND_EXTERNAL_ZETA_LAYER_HOLDOUT_v0_6

Moduł wykonuje dwie oddzielne bramki:

1. **bezpośredni, numeryczny vertex fermion–foton na poziomie jednej pętli** w euklidesowej QED z regulatorem Pauli–Villarsa i regulatorem podczerwonym;
2. **zewnętrzny holdout przypisania bloków zer funkcji ζ do kolejnych warstw**, z równymi kontrolami i bez dostępu predyktora do targetów.

Najważniejszy wynik nie polega na potwierdzeniu wszystkich intuicji. Runtime QED przeszedł wszystkie 24 bramki wykonawcze. Hipoteza, że kolejne kanoniczne bloki zer są uprzywilejowanymi dekoderami kolejnych warstw, **nie przeszła**.

## Wynik w jednym zdaniu

> Osiem poprzecznych tensorów jednopętlowego vertexu jest rzeczywiście potrzebnych w pełnej przestrzeni Lorentza i spinora, lecz w chartcie czterech kotwic Diraca rozdzielają się na **jeden tryb diagonalny zmieniający łoże** oraz **siedem niezależnych trybów transferu**. Bloki zer ζ są pełnorankowymi soczewkami i ich kumulacja poprawia odporność readbacku na szum, ale ich kolejność nie przewidziała niewidzianego przepływu QED lepiej niż zwykłe współrzędne natywne.

## Status

```text
PASS_PV_REGULATED_FULL_ONE_LOOP_TRANSVERSE_VERTEX_AND_BLIND_EXTERNAL_CONTROL__EIGHT_TENSORS_RESOLVE_AS_ONE_DIAGONAL_BED_PLUS_SEVEN_TRANSFER_MODES__CANONICAL_ZETA_LAYER_PRIVILEGE_REJECTED__CONTINUUM_DIMREG_AND_NATURAL_LAYER_DECODER_OPEN
```

```text
bramki wykonawcze: 24/24 PASS
hipotezy naukowe:  0 PASS, 4 FAIL, 2 OPEN
```

## Najważniejsze liczby

```text
punkty kwadratury głównej:        38016
full Ward residual:               2.862091e-16
transverse residual:              3.931572e-11
rekonstrukcja przez 8 tensorów:   2.065177e-07
ranga pełna:                      8
ranga transferu między kotwicami: 7
ranga residualu Hodge:            7
T1 off-diagonal norm:             6.175979e-16
T1 diagonal norm:                 1.790443e+00
```

Holdout obejmuje `24` niewidziane wektory śladu 12D.

```text
mediana błędu ζ:                  2.221753
mediana błędu natywnego Hodge:    0.046554
percentyl kanonicznej kolejności: 0.875244
zysk redundancji 8 bloków:        8.750639×
```

## Uruchomienie

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe RUN_PROOF.py
```

Pełne ponowne przeliczenie:

```powershell
.\.venv\Scripts\python.exe RECOMPUTE_ALL.py
```

Tryb bez otwierania targetów ewaluacyjnych:

```powershell
.\.venv\Scripts\python.exe RECOMPUTE_ALL.py --no-evaluation
```

## Kolejność wykonania holdoutu

```text
frame definitions + predictor
            ↓ hash/freeze
external one-loop QED targets
            ↓
isolated blind workspace bez evaluation/
            ↓ prediction seal
            ↓
dopiero evaluator otwiera targety
```

## Najważniejsze pliki

- `src/full_one_loop_transverse_vertex.py` — jawny integral, propagator, self-energy, Ward, Ball–Chiu i osiem tensorów;
- `src/transverse_hodge_bridge.py` — test 8 tensorów wobec 12 kanałów i residualu Hodge’a;
- `src/external_zeta_holdout.py` — ramy ζ, kontrole, targety, predyktor i evaluator;
- `src/relational_qed_v06_gate.py` — pełna bramka;
- `MINIMAL_CAUSAL_PROOF.py` — krótki audyt dla człowieka;
- `tests/test_qed_full_one_loop_transverse_vertex_external_zeta.py` — testy;
- `docs/HONESTY_AND_CLAIM_BOUNDARY_PL.md` — granica twierdzeń.
