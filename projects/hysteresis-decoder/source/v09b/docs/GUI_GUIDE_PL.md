# GUI — przewodnik

Uruchom:

```powershell
py RUN_GUI.py
```

## Widoki

### Predykcja 3 s

Pomiar, prognoza, niepewność i znane przyszłe wymuszenie.

### Pętle / energia

Pętla histerezy oraz porównanie \(\oint y\,du\) dla pełnych przyszłych obiegów.

### DNA trajektorii / porty

- macierz dwunastu miękkich portów;
- jawne frakcje dwell czterech twarzy;
- raster A/C/G/T zawierający tylko zmiany twarzy.

### Stan jawny

- współczynniki harmoniczne;
- deskryptor wejścia;
- deskryptor wyjścia;
- pamięć latentna.

Nad wykresem widnieje przypomnienie, że żadna z tych liczb nie jest ukryta w DNA.

### Historia / ablacje

Historia energii pętli i porównanie pełnego modelu z zamrożonym stanem, przetasowaną historią, usunięciem DNA trajektorii, brakiem historii i NARX.

## Eksport

Przycisk `Eksport trajektorii i stanu` zapisuje:

```text
CURRENT_TRAJECTORY.dna
CURRENT_TRAJECTORY_STATE.json
CURRENT_MODEL_STATE.json
```
