# RELATIONAL_HYSTERETIC_LAW_DECODER_AND_CAUSAL_CERTIFICATION_BENCHMARK_v0_9B

Korekta reprezentacji modułu `v0.9`: **A/C/G/T koduje wyłącznie dyskretną zmianę twarzy relacyjnej.** Współczynniki pętli, deskryptory wejścia i wyjścia, miękkie porty, czasy przebywania, pamięć oraz wyuczone macierze modelu są jawne w JSON/CSV.

## Najważniejszy kontrakt

```text
TRAJECTORY.dna
    tylko ciąg trójpozycyjnych kodonów:
    wejście / względny obrót / wyjście

TRAJECTORY_STATE.json
    jawne współczynniki, energia, deskryptory,
    porty, dwell, macierz przejść i pamięć

MODEL_STATE.json
    jawne średnie, skale, projekcje pamięci,
    wagi predyktora i niepewność
```

W DNA nie ma serializowanych liczb zmiennoprzecinkowych, nagłówka binarnego, CRC, macierzy ani ukrytego payloadu.

## Algorytm

Każda pełna pętla wejście–wyjście tworzy:

1. jawny imprint harmoniczny odpowiedzi;
2. jawny opis wejścia i wyjścia;
3. jawne dwanaście miękkich portów;
4. jawny stan pamięci historii;
5. krótkie DNA opisujące wyłącznie kolejność zmian czterech twarzy.

W bieżącej, niedomkniętej pętli model aktualizuje jawne współczynniki przez częściowy readback. Prognoza do 3 s może przejść przez kilka następnych pełnych pętli; na każdej granicy rekompiluje trasę DNA oraz aktualizuje jawny stan.

## Wynik dołączonego benchmarku

60 zapieczętowanych prognoz w pięciu niewidzianych światach syntetycznej histerezy:

| Metryka | Wynik |
|---|---:|
| mediana NRMSE, 3 s | `0.0503118` |
| 90 percentyl NRMSE, 3 s | `0.0812698` |
| zamrożony stan | `0.0974204` |
| przetasowana historia | `0.152729` |
| bez historii | `0.956309` |
| bez DNA trajektorii | `0.0504910` |
| błąd energii pętli | `0.160496` |
| zgodność miękkich portów | `0.988585` |
| mediana edit distance DNA | `0.0` |
| pokrycie ±2σ | `0.971761` |
| mediana pętli w horyzoncie | `3` |

Najważniejszy uczciwy rezultat korekty:

> Usunięcie „pełnego genomu-kontenera” nie pogorszyło predykcji. Sama trasa DNA daje obecnie tylko około `0.35%` poprawy względem ablacji bez DNA. Główną moc predykcyjną niesie jawny stan ciągły i jego historia. DNA jest dziś topologicznym opisem trajektorii, a nie udowodnionym uniwersalnym sterownikiem.

## Uruchomienie

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File .\START_WINDOWS.ps1
```

GUI:

```powershell
py RUN_GUI.py
```

Pełny benchmark:

```powershell
py RECOMPUTE_ALL.py
```

Dowód i testy:

```powershell
py RUN_PROOF.py
```

## Format CSV do GUI

```csv
time,input,output
0.00,0.0,0.0
0.01,0.1,0.3
```

`input` jest znanym przyszłym wymuszeniem — portem środowiska. `output` po chwili predykcji jest ukryty przed runtime'em.

## Najważniejsze pliki

- `src/trajectory_dna.py` — wyłącznie kod zmian twarzy;
- `src/explicit_state.py` — jawny stan pętli i modelu;
- `src/continuous_dna_model.py` — predyktor historyczny;
- `src/certification.py` — sygnał, energia, porty i DNA;
- `src/blind_execute.py` — izolowany runtime;
- `src/gui_app.py` — GUI;
- `genomes/EXAMPLE_TRAJECTORY.dna` — przykładowa trasa;
- `genomes/EXAMPLE_TRAJECTORY_STATE.json` — jej jawny stan;
- `genomes/EXAMPLE_MODEL_STATE.json` — jawny wyuczony model;
- `results/causal_certificate.json` — końcowy certyfikat.

## Granica twierdzeń

Pakiet jest kontrolowanym benchmarkiem syntetycznym Bouc–Wen-like. Nie pokazuje jeszcze przewagi na publicznym Bouc–Wenie, Silverboxie ani urządzeniu rzeczywistym. Nie pokazuje również, że A/C/G/T sam tworzy i steruje uniwersalnym prawem. Pokazuje uczciwszą architekturę: mały kod topologiczny plus jawny, audytowalny stan.
