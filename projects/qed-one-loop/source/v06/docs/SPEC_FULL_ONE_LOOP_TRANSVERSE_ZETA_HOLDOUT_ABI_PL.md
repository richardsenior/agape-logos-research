# Specyfikacja ABI v0.6

## OneLoopVertexCrystal

```text
identity
longitudinal_readback:
    A(p²), B(p²)
    Ward residual
    MOM Z1=Z2 witness
transverse_port:
    8 tensor coefficients
    basis witness
    regulator witness
    quadrature uncertainty
four_anchor_projection:
    12 directed channels
    1 diagonal bed update
    7 independent transfer directions
uncertainty:
    PV convergence
    quadrature convergence
    continuum debt
```

## LayerFrame / BlindPrediction

```text
LayerFrame:
    source id
    six frequencies
    12x12 frame
    rank
    condition number
    freeze witness

BlindPrediction:
    training traces only
    fixed predictor
    no evaluation directory
    prediction witness
```

Zakazane są: dostęp do targetów przed seal, rodzinne hiperparametry, zmiana kolejności zer po unblindzie, utożsamienie równych wymiarów z fizycznym izomorfizmem oraz ukrywanie FAIL.
