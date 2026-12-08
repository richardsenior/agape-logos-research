# MRK v0.25L

Bramka bada endogeniczne narodziny lokalnej gramatyki warstw oraz składanie praw residualnych w relacyjnym operadzie, bez globalnego kompilatora i wspólnego zegara.

## Uruchomienie

```bash
python VERIFY_PROTOCOL.py
python RUN_TESTS.py
python RUN_GATE.py
python VERIFY_MANIFEST.py
```

## Główny wynik

- 30 dokładnych świadków w 3D;
- 4 lokalne sekcje;
- nakładki `2, 2, 2` i puste przecięcie globalne;
- `0` par o równych lokalnych epokach;
- 2 prawa pierwotne;
- 1 prawo wyprowadzone jako złożenie operadowe;
- niezależny kompilator odwrotny;
- dokładny roundtrip zdarzenie po zdarzeniu;
- 64/64 kryteriów i 279/279 testów.

Pełne omówienie znajduje się w `REPORT_PL.md`.
