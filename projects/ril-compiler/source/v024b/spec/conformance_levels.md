# Poziomy konformancji MRK‑RIL v0.24B

| Poziom | Wymaganie |
|---|---|
| S0 | Specyfikacja filaru daje się skompilować bez zmiany rdzenia. |
| S1 | `decode(encode(x))` zachowuje zadeklarowane obserwable. |
| S2 | Typy portów, legalność tras i kolejność są zachowane. |
| S3_STRUCTURAL | `WRITE`, `RECHART` i runtime spełniają kontrakt. |
| S4_SCHEMA | Niezależne adaptery wykonuje ten sam interpreter i zestaw obowiązków. |
| S4_MECHANISM | Ten sam zamrożony operator przechodzi holdout bez refitu i ponad nulle. |

`S4_SCHEMA` nie implikuje `S4_MECHANISM`.
