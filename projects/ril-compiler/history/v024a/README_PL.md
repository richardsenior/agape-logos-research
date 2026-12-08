# MRK v0.24A — MRK‑RIL 1.0

Pakiet zamraża wspólny język pośredni filarów MRK i sprawdza go na dwóch niezależnych adapterach:

- formalnym, wyczerpującym nośniku geometrii/topologii `D4 × C2`;
- rzeczywistym zapisie EEG `UCI EEG Eye State`, z interwencjami reprezentacyjnymi wykonywanymi offline.

## Werdykt

```text
PASS_MRK_RIL_1_0_FREEZE_WITH_FORMAL_GEOMETRY_AND_MEASURED_EEG_S3_STRUCTURAL_CONFORMANCE_AND_S4_SCHEMA_TRANSFER__COMMON_MECHANISM_NOT_CERTIFIED
```

Osiągnięto:

- `S0`, `S1`, `S2` — PASS;
- `S3_STRUCTURAL` — PASS;
- `S4_SCHEMA` — PASS;
- `S3_PHYSICAL` — NOT_TESTED;
- `S4_MECHANISM` — NOT_CERTIFIED.

To znaczy: ten sam interpreter, alfabet operacyjny i zestaw obowiązków formalnych obsługuje oba filary bez zmiany rdzenia. Nie znaczy to jeszcze, że geometria i EEG realizują ten sam mechanizm fizyczny albo ten sam minimalny iloraz.

## Zamrożony alfabet

```text
ROUTE
WRITE
RECHART
```

`EXTEND` pozostaje zablokowaną metaoperacją. Może zostać otwarte wyłącznie przez certyfikat:

```text
CLOSED ∧ FUTURE_DISTINGUISHABLE ∧ NONEXACT_IN_FROZEN_LANGUAGE
```

`FOLD`, `CLOSE`, `RESIDUAL`, `HOLONOMY`, `CARRY` i `LIFT` są konstrukcjami pochodnymi, nie dodatkowymi prymitywami.

## Uruchomienie

Linux:

```bash
python3 -m pip install -r requirements.txt
python3 RECOMPUTE_ALL.py
```

Windows PowerShell:

```powershell
py -m pip install -r requirements.txt
py RECOMPUTE_ALL.py
```

## Wyniki walidacji

| Audyt | Wynik |
|---|---:|
| Kryteria bramki | **53/53 PASS** |
| Kontrole | **22/22 PASS** |
| Obowiązki międzyfilarowe | **12/12 PASS** |
| Testy automatyczne | **1204 passed, 0 failed** |
| Deterministyczna regeneracja | **17/17 identycznych** |
| Figury | **20** |

Najważniejsze dokumenty:

- `MRK_v0_24A_WYNIK_GLOWNY_PL.md`
- `RAPORT_MRK_v0_24A.md`
- `FOUNDATIONS_EXTENSION_MRK_v0_24A.md`
- `THEOREM_MAP_PL.md`
- `spec/MRK_RIL_1_0_SPEC_PL.md`
