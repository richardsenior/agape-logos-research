# Architektura 3+1

## Stan punktowany

\[
\mathfrak X_i=
\left(
\mathsf P_i
\mid
M_i^\Omega,
M_i^{own},
M_i^{rel}
\right).
\]

- `P` — aktualny kontrakt powrotu i chart;
- `M^Ω` — pamięć wspólna, już zapieczętowana;
- `M^own` — prywatne niedomknięcie;
- `M^rel` — niedomknięcie należące do relacji.

`UNKNOWN` jest escrow routingu, nie czwartym trwałym typem pamięci.

## Cykl konstytucyjny

```text
FLOW
  ↓ lokalne składanie
RETURN
  ↓ pełny winding i SEAL
RELATIONAL CARRY
  ↓ minimalny LIFT
NEW CENTER
```

## Jedna przyczyna, trzy odczyty

- audyt sektora wzrostu lokalnego daje wartość nazywaną `e`;
- audyt odległości pełnego powrotu daje `2π`;
- audyt dominującego widma LIFT daje `φ`.

Stałe nie są współrzędnymi stanu. Są nazwami trzech niezmienników operacji.

## Migracja pamięci

\[
M^{rel}_{AB}\xrightarrow{LIFT}M^{own}_{C_{AB}}.
\]

To, co dla `A` i `B` było pamięcią sposobu bycia razem, staje się pamięcią własną centrum relacji `C_AB`.

## Wspólne refinowanie

Dla atomów rozdzielonych na podkomórki sprawdzono:

\[
P\,T_{fine}=T_{coarse}\,P.
\]

Dzięki liniowości i całkowitemu rachunkowi atomów residual mostu wynosi dokładnie zero. W sektorze lokalnego przepływu residual pomiędzy rozdzielczościami jest niezerowy, jawny i malejący.
