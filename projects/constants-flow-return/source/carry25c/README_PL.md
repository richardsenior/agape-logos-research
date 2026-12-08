# MRK_RAW_RELATIONAL_CARRY_MULTIPLICITY_SELECTION_AND_PREDICTIVE_RANK_LIFT_BIRTH_v0.25C

Bramka usuwa założenie v0.25B, że pełny winding musi przekazywać dokładnie jeden carry.

## Wynik

```text
PASS_ENDOGENOUS_PREDICTIVE_CARRY_RANK
PASS_K_GREATER_THAN_ONE_ADMISSIBLE
PASS_GOLDEN_AS_RANK_ONE_BRANCH
PASS_COLLAPSED_K_REQUIRES_SUBLATTICE_OR_TAG
PASS_FLOW_RETURN_CLOCK_COUPLING
NO_UNIVERSAL_K_SELECTED
NO_PHYSICAL_CLAIM
```

Najważniejsza definicja:

\[
k=\operatorname{rank}(\text{dokładnej mapy residual}\to\text{przyszłość}).
\]

Bramka wykryła legalne przypadki `k=0,1,2,3,4`. Dwa surowe kanały mogły skompresować się do `k=1`, a nowe kierunki mogły ujawniać się dopiero przy dłuższym horyzoncie.

Dla `k` niezależnych carry pełnokratowy LIFT wymaga stanu o wymiarze `k+1`. Dwuslotowy zapis z mnożnikiem `k>1` jest odwracalny tylko na podkracie albo po zachowaniu znacznika kongruencji.

Złota proporcja pozostaje dokładnie gałęzią `k=1`; nie jest uniwersalnym widmem każdej relacji.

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
python VERIFY_PROTOCOL.py
python RUN_TESTS.py
python RUN_GATE.py
python RUN_CONTROLS.py
python BUILD_MANIFEST.py
python VERIFY_MANIFEST.py
```

## Najważniejsze pliki

- `REPORT_PL.md` — pełna interpretacja;
- `config/frozen_protocol.json` — zamrożony protokół;
- `mrk_core/` — dokładny kernel bez nazwanych stałych i oczekiwanych rang;
- `audit/` — nazwanie widm i kontrole architektury;
- `outputs/current_run/` — komplet danych bramki;
- `figures/` — wykresy rzędu, widm i kontraktów;
- `docs/06_GRANICE_TWIERDZEN_PL.md` — granice wyniku.

## Najważniejsze ograniczenie

Domeny residualne są dokładnymi liniowymi środowiskami kontrolnymi. Następna bramka powinna wytworzyć residuale bezpośrednio ze sprzężonych obręczy FLOW–RETURN, bez podawania gotowych macierzy przejścia.
