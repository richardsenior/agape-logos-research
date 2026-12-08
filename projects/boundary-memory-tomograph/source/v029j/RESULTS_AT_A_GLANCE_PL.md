# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

## Wynik w skrócie

Bramka usuwa trzy założenia rodzica v0.29I: **nie podaje par portów, podziału na rodziny A/B ani bazy wspólność–różnica**. Tomograf dostaje wyłącznie wieloskalowe odpowiedzi brzegowe ośmiu anonimowych portów oraz ograniczoną możliwość zaciskania pojedynczego portu.

### Wynik ślepy

- klasy mechanizmu: **31/31**;
- mikropary: **27/27** identyfikowalnych światów;
- większe rodziny: **27/27**;
- grupy o tym samym końcowym błysku/dynamice: **8/8**;
- hierarchie wybrane aktywnie: **4/4**;
- operacyjny rząd pamięci — punktowo: **26/31** światów i **88/93** skal;
- przedział rzędu pamięci: **31/31** światów i **93/93** skal;
- maksymalny błąd fazy: **5.672e-04 rad**; promienia: **4.659e-04**;
- średni budżet: **24.516**, maksimum **28/32** zapytań.

### Najmocniejszy wynik

W pierwszym dynamicznym przekroju część wspólna i różnicowa każdej małej domeny celowo kasują ślad partnerstwa. Trafność pojedynczego laga wynosi tylko **15.7%**. Ta sama struktura odczytana z historii wielu lagów daje **100%**.

Małe domeny są rozpoznawane na skalach 1–3, lecz płaski ranking na skalach 4–6 spada do 0%. Po dziedziczeniu ich certyfikatu przez pamięć pozostają zachowane w 100%, podczas gdy większe rodziny i globalna relacja pochodna kolejno dojrzewają.

### Aktywne odkrywanie

W biernie symetrycznych światach pozostaje 105 parowań. Zaciski wybrane przez entropię redukują hipotezy:

\[
105\rightarrow15\rightarrow3\rightarrow1,
\]

a jeden dodatkowy zacisk wybiera jeden z trzech podziałów mikrodomen na dwie rodziny. Świat aktywny zużywa 28 zapytań, bierny 24.

### Odporność

- przy głównym szumie 0.0025: pełna trafność klasy, par i rodzin;
- przy 1% szumu: **94.8%** klas i 100% par;
- do 8% szumu: 100% mikropar;
- przy 12%: **73.9%** par z pamięci;
- w całym audycie: **0** fałszywych awansów do spójnego splotu pochodnego.

### Werdykt

```text
PASS_UNKNOWN_MICRODOMAIN_INVOLUTIONS_27_OF_27
PASS_UNKNOWN_MACRO_FAMILIES_27_OF_27
PASS_ACTIVE_HIERARCHY_SELECTION_4_OF_4
PASS_DOMAIN_CASCADE_WITH_INHERITED_IDENTITY
PASS_DERIVATIVE_BRAID_VS_CORRELATION_CONTROLS
PASS_ALL_8_ENDPOINT_GENEALOGY_GROUPS
PASS_NO_FALSE_COHERENT_BIRTHS_IN_NOISE_AUDIT

NO_GO_SINGLE_SNAPSHOT_DOMAIN_IDENTITY
NO_GO_FLAT_REDETECTION_AS_SCALE_IDENTITY
NO_GO_CORRELATION_AS_DERIVATIVE_RELATION
NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_PRIVATE_REALISATION_FROM_BOUNDARY_EQUIVALENCE

OPEN_UNKNOWN_PORT_COUNT
OPEN_NONLINEAR_NONSTATIONARY_DOMAINS
OPEN_RAW_CONTINUOUS_PHYSICAL_STREAM
RH_PROVED = false
```
