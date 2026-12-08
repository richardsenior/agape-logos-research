# Certyfikacja przyczynowa v0.9B

Certyfikat nie opiera się wyłącznie na NRMSE.

## Bramy

1. predykcja 0.5–3 s;
2. energia pełnej pętli \(\oint y\,du\);
3. zgodność dwunastu jawnych portów;
4. edit distance DNA zmian twarzy;
5. stabilność free-run;
6. pokrycie niepewności;
7. przewaga prawidłowej historii nad ablacjami;
8. brak targetów w blind runtime;
9. jawny model i brak numerycznego payloadu w DNA.

## Ablacje

```text
frozen_state
    jawny stan nie ewoluuje między pętlami

shuffled_history
    kolejność pamięci jest zniszczona

no_history
    pozostaje tylko mapa wejście → odpowiedź

no_trajectory_dna
    topologiczny podpis A/C/G/T jest zastąpiony średnią treningową

ridge_narx
    standardowy baseline
```

Wynik ablacji `no_trajectory_dna` jest raportowany diagnostycznie, lecz nie jest wymaganą bramką. W bieżącym benchmarku jego pogorszenie wynosi tylko około 0.35%, więc nie ma podstaw twierdzić, że DNA jest głównym nośnikiem predykcji.
