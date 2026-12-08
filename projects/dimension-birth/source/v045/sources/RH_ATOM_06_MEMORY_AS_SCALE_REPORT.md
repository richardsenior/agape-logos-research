# RH_ATOM_06 — Memory as Scale Probe

## Core thesis

Memory is not primarily “past”. Memory is current structure at another scale. The RH atom lets us test this by asking whether vertical derivatives and high modes carry traces of the under-structure at the zero-handles.

## Derivative → scale sensitivity

| derivative r | mean k-center | effective scale 1/k | high k≥6 energy | band |
|---:|---:|---:|---:|---|
| 0 | 1.008 | 0.9921 | 0.001% | surface_body_low_modes |
| 1 | 1.046 | 0.9565 | 0.047% | surface_body_low_modes |
| 2 | 1.708 | 0.5855 | 3.325% | transition_mid_modes |
| 3 | 18.444 | 0.0542 | 73.786% | vertical_tail_mixed |
| 4 | 30.769 | 0.0325 | 99.579% | deep_tail_high_modes |
| 5 | 33.966 | 0.0294 | 99.992% | deep_tail_high_modes |
| 8 | 37.083 | 0.0270 | 100.000% | deep_tail_high_modes |
| 12 | 38.302 | 0.0261 | 100.000% | deep_tail_high_modes |

Interpretation: higher derivatives act like a scale microscope. But they do not give a one-to-one scale label; they weight all modes by powers of k and therefore expose smaller scales increasingly strongly.

## Under-structure trace in high modes

For a normalized atom B(x)=Σ c_k sin(kπx), the high-k tail obeys the boundary-jet ladder:

```text
c_k ≈ 2[(-1)^k B"(1)-B"(0)]/(πk)^3
      - 2[(-1)^k B⁽⁴⁾(1)-B⁽⁴⁾(0)]/(πk)^5 + ...
```

Using k=57..64 on selected atoms, even/odd tail values recover endpoint curvature B"(0), B"(1).

- f2-left median relative recovery error: 0.000375547

- f2-right median relative recovery error: 0.000345197

- direct order-3 row median relative error: 0.000457608

- order-5 after subtracting f2 median relative error: 0.0836071


This supports the thesis: the vertical tail carries the under-structure of the handles. The first under-layer is clean; deeper layers require more precise endpoint jets.

## Is every derivative a scale?

Partly. Even endpoint derivative pairs are assigned to asymptotic scale layers k^{-3}, k^{-5}, k^{-7}, ... . But derivative order alone is not scale. It is a scale-sensitivity operator. There is also another direction: side/perspective of the membrane and parity/endpoint-pairing.

## Pillar translation

See CSV pillar map. Core translation: memory = current lower-scale organization that allows return through the membrane. Past is not a separate object; it is present structure at another scale.

## Output files

- summary: /mnt/data/rh_atom_06_memory_as_scale_summary.json

- derivative scale map: /mnt/data/rh_atom_06_derivative_scale_map.csv

- tail recovery: /mnt/data/rh_atom_06_tail_recovery_by_interval.csv

- pillar map: /mnt/data/rh_atom_06_memory_scale_pillar_map.csv
