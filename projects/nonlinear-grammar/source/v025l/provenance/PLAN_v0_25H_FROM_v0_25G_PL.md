# Plan pochodzenia v0.25H z v0.25G

v0.25H zachowuje bez zmian:

- dokładną konstytucję pamięci `3+1`;
- warstwę narodzin centrum, żywego escrow i `SEAL/REOPEN`;
- skończoną rozdzielczość, ograniczony błąd i energetyczny kontrakt v0.25F;
- endogeniczny scheduler, napływ zasobu, legalny `WAIT`, dryf oraz komplementarność perspektyw v0.25G;
- audyty nazwanych niezmienników i czystości kernela.

v0.25H dodaje:

1. `mrk_core/multi_center.py` — autonomiczne centra, publiczne kontrakty świadków, wspólną sondę, szeregowy podział kosztu oraz granice autoryzacji;
2. `mrk_core/multi_center_experiment.py` — kampanię wzajemnego rusztowania, kampanię napływu zasobu, kontrolę asymetrycznej autoryzacji, kontrolę redundancji, ablacją izolowanych centrów i kontrole integralności;
3. audyty `multi_center_*` sprawdzające prywatność, wzajemną redukcję niepewności, bilans kosztów i warunki narodzin centrum relacji;
4. testy dotyczące rusztowania, ekonomii sondy, kontraktu świadka i pełnej bramki.

Główna zmiana ontologiczna polega na tym, że porty nie należą już do jednego observera. Każdy port jest zakorzeniony w osobnym centrum posiadającym własną pamięć i zasób. Wspólna pamięć nie powstaje przez centralne skopiowanie posteriorów, lecz przez przecięcie ograniczonych świadków przyszłości.

Reguła kosztowa jest jawnie zamrożonym kontraktem tej bramki, a nie uniwersalnym prawem ekonomii. Publiczny katalog dziewięciu hipotez pozostaje ostatnim centralnym elementem, który powinna usunąć v0.25I.
