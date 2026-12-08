# MRK Relational Pillar Adapter Compiler and Blind Bisimulation v0.24B

Pakiet zawiera zamrożony kompilator adapterów MRK‑RIL 1.0, formalnie zaślepioną próbę bisymulacji oraz test bezrefitowego transferu operatora EEG na EEG holdout, białka i wodę.

## Werdykt

```text
PASS_ADAPTER_COMPILER_AND_BLIND_BISIMULATION_EVALUATOR_WITH_EXACT_OPAQUE_FORMAL_RECOVERY_AND_SINGLE_EDGE_REJECTION__EEG_HOLDOUT_PROTEIN_AND_WATER_COMMON_OPERATOR_NOT_CERTIFIED
```

Kompilator, runtime i formalny evaluator przeszły. Wspólny mechanizm nie został certyfikowany.

## Uruchomienie

Linux:

```bash
./START_LINUX.sh
```

Windows PowerShell:

```powershell
.\START_WINDOWS.ps1
```

Minimalne uruchomienie:

```bash
python RUN_ANALYSIS.py
python RUN_TESTS.py
python RUN_GATE.py
```

## Najważniejsze pliki

- `MRK_v0_24B_WYNIK_GLOWNY_PL.md` — wynik główny;
- `RAPORT_MRK_v0_24B.md` — pełny raport;
- `spec/adapter_source.schema.json` — schemat kompilatora;
- `src/adapter_compiler.py` — kompilator;
- `src/bisimulation.py` — ewaluator;
- `results/empirical_transfer.json` — pełne wyniki;
- `config/protocol_seal.json` — zamrożenie protokołu.

## Granica

Formalny challenge jest zaślepiony względem ukrytego izomorfizmu. Część empiryczna jest zapieczętowanym replayem po eksploracji, nie niezależnym blindem.
