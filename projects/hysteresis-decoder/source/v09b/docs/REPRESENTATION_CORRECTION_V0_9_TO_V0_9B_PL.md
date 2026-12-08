# Korekta reprezentacji v0.9 → v0.9B

## Co było niepoprawne pojęciowo

W `v0.9` funkcja `encode_full_genome()` zamieniała bajty zawierające współczynniki, porty, pamięć i deskryptory na alfabet `A/C/G/T`. Był to poprawny kontener danych, ale jego nazwanie „DNA” sugerowało, że odkryliśmy uniwersalny kod generatywny.

Predyktor nie potrzebował tego kontenera do działania. Pełny genom służył głównie do serializacji i kontroli checksumy.

## Co zmieniono

Usunięto całkowicie:

```text
encode_full_genome
decode_full_genome
MAGIC header
bytes → A/C/G/T
CRC jako część DNA
pełny genom z liczbami float
```

Pozostało:

```text
A/C/G/T = trasa zmian czterech twarzy
```

Wszystkie liczby są jawne w JSON:

```text
coefficients
input_descriptor
output_descriptor
soft_ports
transition_matrix
dwell_fractions
history_state
learned_model_matrices
```

## Dodatkowa korekta trajektorii

DNA zapisuje wyłącznie zmianę twarzy. Długie pozostawanie na tej samej twarzy nie produkuje kodonu `BOUND`; jego czas jest jawny w `dwell_fractions`.

Krótkie, przejściowe wizyty poniżej prerejestrowanego progu 4% pętli są pozostawione w ciągłym stanie i dwell, ale nie otrzymują osobnego dyskretnego kodonu. Dzięki temu trasa nie reaguje nadmiernie na drobny jitter granicy twarzy.

## Wynik korekty

Predykcja pozostała praktycznie na tym samym poziomie:

```text
v0.9  mediana NRMSE 3 s ≈ 0.04888
v0.9B mediana NRMSE 3 s ≈ 0.05031
```

Ablacja samego DNA trajektorii:

```text
pełny model:             0.0503118
bez DNA trajektorii:     0.0504910
względna poprawa:        0.355%
```

To oznacza, że obecny model nie może uczciwie twierdzić, iż kod A/C/G/T sam steruje predykcją. Trasa DNA jest czytelnym dyskretnym imprintem topologii; główny predyktor opiera się na jawnym stanie ciągłym i historii.
