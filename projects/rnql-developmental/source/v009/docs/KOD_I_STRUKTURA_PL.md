# Kod i struktura

```text
src/rnql_developmental_local_zero_fiber_learner/
├── world.py          ukryty świat i osobny holdout
├── kinematics.py     styczna, krzywizna, segmentacja, local zero
├── quotient.py       nuisance fiber i iloraz stanów
├── actions.py        return periods i autonomiczny split włókna
├── atlas.py          współrzędne Z3×Z4×Z5 i jawne dziury
├── contextual.py     reguła wyboru wariantu przez kontekst
├── chart.py          exact observer chart rzędu 0/1/2
├── decode.py         frozen holdout decoding
├── memory.py         wzrost pamięci minimalnej relacji
├── controls.py       ablacjе, gauge i kontrole anty-tautologiczne
├── signal_probe.py   diagnostyka WAV i real-signal firewall
├── kernel_bridge.py  compiler/decompiler/runtime kernela v0.1
├── learner.py        train-only orchestration
├── report.py         raport główny
├── serialization.py  stabilny JSON
└── cli.py            rnql-local-zero
```

## Przepływ wykonania

```text
uninterrupted motor trace
→ learned direction atlas
→ curvature-return segmentation
→ relation-local zero cells
→ same-state nuisance fiber
→ state quotient
→ coarse action maps
→ predictive-return fiber split
→ primitive product atlas
→ contextual effect rule
→ exact pairwise observer chart
→ pre-unblind fingerprint
→ frozen holdout
```

## Granice kodu

- `world.py` zawiera prawdę ukrytą i nie może być importowany przez algorytmy learnera.
- `decode.py` używa prawdy dopiero w części ewaluacyjnej po fingerprinting.
- w kodzie normatywnym nie ma literałów `float`;
- nie ma zależności runtime;
- model nie używa optymalizatora ani tolerancji numerycznej;
- wszystkie mapy są skończone i dokładne.

## Uruchomienie

```bash
python -m pip install dist/rnql_developmental_local_zero_fiber_learner-0.9.0-py3-none-any.whl
rnql-local-zero witness --root .
```

Diagnostyka własnego PCM16 WAV:

```bash
rnql-local-zero probe-wav signal.wav --output reports/signal_diagnostic.json
```

Wynik `probe-wav` jest zawsze diagnostyką adaptera. Sam w sobie nie tworzy claimu naukowego.
