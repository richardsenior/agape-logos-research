# MRK_POINTED_3PLUS1_FLOW_RETURN_MINIMAL_LIFT_AND_ENDOGENOUS_GOLDEN_SPECTRUM_v0.25B

Bramka sprawdza, czy minimalna konstytucja MRK wybiera prawo skali bez podawania kernelowi `e`, `π`, `φ`, funkcji trygonometrycznych, funkcji wykładniczej ani ciągu Fibonacciego.

## Wynik

```text
PASS_COMMON_3PLUS1_KERNEL
PASS_FLOW_RETURN_COUPLING
PASS_ENDOGENOUS_GOLDEN_LIFT
CONDITIONAL_ON_FROZEN_MINIMALITY_AXIOMS
NO_PHYSICAL_CLAIM
```

Wybrany operator:

\[
T=\begin{pmatrix}1&1\\1&0\end{pmatrix}.
\]

Kernel wybiera go wyłącznie przez:

- obecność zachowanej całości i poprzedniego carry;
- całkowity, nieujemny rachunek atomów;
- dokładny readback (`|det T|=1`);
- dwuslotową pamięć;
- minimalną liczbę kopii źródeł.

Dopiero zewnętrzny audytor nazywa dominujący stosunek projektowy `φ`.

## Uruchomienie

Linux:

```bash
./START_LINUX.sh
```

Windows PowerShell:

```powershell
.\START_WINDOWS.ps1
```

Ręcznie:

```bash
python RUN_TESTS.py
python RUN_GATE.py
python RUN_CONTROLS.py
python BUILD_MANIFEST.py
python VERIFY_MANIFEST.py
```

## Najważniejsze pliki

- `REPORT_PL.md` — pełna interpretacja wyniku;
- `config/frozen_protocol.json` — zamrożone kryteria;
- `mrk_core/` — czysty kernel bez nazwanych stałych;
- `audit/` — odseparowany audytor i kontrole;
- `outputs/current_run/` — dane i werdykt;
- `figures/` — wykresy zbieżności i macierz bramki;
- `docs/05_GRANICE_TWIERDZEN_PL.md` — dokładna granica wyniku.

## Najważniejsze ograniczenie

Bramka wykazuje jednoznaczność operatora **po przyjęciu**, że pełny winding przekazuje jedną zachowaną całość i jeden nieredukowalny carry. Nie wykazuje jeszcze, że surowa dynamika każdej domeny sama wybiera krotność carry równą jeden. To jest zadanie v0.25C.
