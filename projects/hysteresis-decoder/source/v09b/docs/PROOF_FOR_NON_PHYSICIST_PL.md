# Dowód czytelny bez specjalistycznej matematyki

Uruchom:

```powershell
py MINIMAL_CAUSAL_PROOF.py
```

Program sprawdza między innymi:

1. brak przyszłego wyjścia w runtime;
2. poprawną prognozę 3 s;
3. znaczenie historii;
4. energię pętli;
5. zgodność portów;
6. poprawność trasy DNA;
7. że każdy kodon zmienia twarz;
8. brak funkcji kodującej bajty w A/C/G/T;
9. jawne współczynniki i pamięć;
10. jawne macierze wyuczonego modelu.

Najważniejszy test można przeczytać bez fizyki:

```text
otwórz plik .dna
→ są tam tylko A/C/G/T i legalne zmiany twarzy

otwórz *_STATE.json
→ wszystkie liczby są nazwane i widoczne
```
