# Format danych i eksportów

## Dane wejściowe CSV

```csv
time,input,output
```

## DNA

Plik `.dna` jest tekstem A/C/G/T. Co trzy znaki:

```text
entry / relative turn / exit
```

Dwell nie jest zapisywany w DNA.

## Stan trajektorii

`*_TRAJECTORY_STATE.json` zawiera jawnie:

```text
continuous_loop_imprint.coefficients
input_descriptor
output_descriptor
soft_ports
dwell
transition_matrix
history_state
```

## Stan modelu

`*_MODEL_STATE.json` zawiera wszystkie wyuczone macierze i skale potrzebne do audytu modelu.
