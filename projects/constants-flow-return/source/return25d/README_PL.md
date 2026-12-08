# MRK v0.25D

Bramka usuwa gotowe macierze domen z v0.25C. Sieci powstają z lokalnej gramatyki zorientowanych obręczy, wymiernych sprzężeń i portów observera. Pełna mapa powrotu jest generowana przez wykonanie prymitywów, a następnie audytowana pod kątem:

- dokładnego rzędu przyszłości;
- domknięcia przestrzeni predykcyjnej przez lokalny operator orientacji `J`;
- rzędu modułu carry;
- rozróżnienia relacji równoległych, centrum scalonego i ilorazu perspektywy;
- stabilności po refinowaniu, zmianie chartu i zmianie kroku odczytu;
- lokalnej zależności rzędu w sondzie nieliniowej.

## Uruchomienie

Linux:

```bash
./START_LINUX.sh
```

Windows PowerShell:

```powershell
./START_WINDOWS.ps1
```

Lub osobno:

```bash
python VERIFY_PROTOCOL.py
python RUN_GATE.py
python RUN_TESTS.py
python BUILD_MANIFEST.py
python VERIFY_MANIFEST.py
```

Główny wynik znajduje się w `REPORT_PL.md`.
