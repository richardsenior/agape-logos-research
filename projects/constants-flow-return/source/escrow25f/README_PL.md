# MRK v0.25F

**MRK_FINITE_RESOLUTION_ESCROW_HYSTERESIS_AND_ENERGY_BOUNDED_SEAL_REOPEN_v0.25F**

Bramka rozszerza dokładną architekturę v0.25E o observera posiadającego:

- skończoną rozdzielczość portu;
- ograniczony i kwantowany błąd pomiaru;
- skończoną energię aktywnego sondowania;
- skończony budżet aktywacji i podtrzymania pamięci;
- histerezę wynikającą z certyfikowanych granic niepewności;
- żywe escrow aktualizowane także podczas zapieczętowania.

Decyzja używa jednej granicy wynikającej z rozdzielczości:

- `REOPEN`, gdy dolna granica wpływu ukrytego modułu przekracza promień rozdzielczości i zasoby są wystarczające;
- `SEAL/RESEAL`, gdy górna granica mieści się w promieniu rozdzielczości;
- `HOLD`, gdy przedział przecina granicę — wtedy pozostaje poprzedni stan.

## Uruchomienie

```bash
python FREEZE_PROTOCOL.py
python VERIFY_PROTOCOL.py
python RUN_GATE.py
python RUN_TESTS.py
python VERIFY_MANIFEST.py
```

Główny raport: `REPORT_PL.md`.

Wynik jest strukturalny i warunkowy na zamrożony model ograniczonego błędu, kwantyzacji, energii oraz liniową gramatykę returnów z v0.25E. Nie jest twierdzeniem fizycznym.
