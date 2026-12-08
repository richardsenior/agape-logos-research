# Plan pochodzenia v0.25G z v0.25F

v0.25G zachowuje bez zmian:

- dokładną kotwicę narodzin centrum z v0.25E;
- skończoną rozdzielczość, set-membership, żywe escrow i energetyczny kontrakt v0.25F;
- trzy miejsca pamięci oraz lokalną perspektywę `3+1`.

Dodaje:

1. `mrk_core/adaptive_schedule.py` — generator dryfującej monodromii, krytyczne amplitudy, identyfikowalność kanałów i scheduler leksykograficzny;
2. `mrk_core/adaptive_experiment.py` — kampanie z napływem energii, legalnym `WAIT`, dryfem i kontrolami kontraktu;
3. audyty v0.25G;
4. testy schedulera, odnawiania zasobu, dryfu oraz rusztowania perspektyw.

Zamrożona geometryczna sekwencja sond jest wyłącznie kontrolą i nie jest dostępna schedulerowi adaptacyjnemu.
