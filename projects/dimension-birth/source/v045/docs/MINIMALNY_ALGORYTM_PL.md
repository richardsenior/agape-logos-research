# Minimalny algorytm

## Wejście

```text
alias źródła
jedna lub więcej funkcji skalarnych x_j(t)
przedział obserwacji [a,b]
zamrożona konfiguracja
```

Pierwsza funkcja jest nośnikiem portów. Pozostałe funkcje nie mogą zmieniać podziału discovery/holdout ani położenia bazowych komórek.

## Procedura

```python
ports = transverse_zero_ports(x0)
loops = same_orientation_zero_to_zero_to_zero(ports)

train, holdout = chronological_split(loops)
phase_fraction = choose_stereo_phase_on_discovery_only(x0, train)

for loop in loops:
    descriptor[loop] = concatenate(
        stereo_cordon_descriptor(xj, loop, phase_fraction)
        for xj in observables
    )

template = mean(descriptor[train])
residual = descriptor - template
basis_frequencies = []
certificates = []

while residual_energy_is_material(residual):
    f, A, B = choose_frequency_on_discovery_only(residual)
    candidate = A*cos(2*pi*f*i) + B*sin(2*pi*f*i)

    if not heldout_transfer(candidate):
        return ROUTE
    if not beats_order_permutation_null(candidate):
        return ROUTE
    if not two_faces_or_legal_delay_completion(candidate):
        return ROUTE
    if not one_step_transport(candidate):
        return ROUTE
    if not two_step_cocycle(candidate):
        return ROUTE

    if f in bounded_integer_lattice(basis_frequencies):
        certificates.append(HARMONIC_OR_MIXED_CHILD)
    else:
        basis_frequencies.append(f)
        certificates.append(INDEPENDENT_VERTICAL_CORDON)

    residual -= candidate

return atlas_dimension = 1 + len(basis_frequencies)
```

## Zamrożone bramki

Najważniejsze parametry v0.4.5-dev:

```text
profile bins                         32
discovery fraction                  0.65
frequency interval                  (0.02, 0.48) cyklu/komórkę
minimum discovery explained         0.45
minimum holdout explained           0.35
minimum order excess                0.20
minimum observed vertical cycles    1.50
maximum transition residual         0.90
maximum cocycle residual            0.90
integer lattice tolerance           0.0125
integer lattice order               4
maximum independent births          3
residual tail stop                   0.04
maximum unresolved pass tail        0.065
```

Parametry nie są normą uniwersalną. Są zamrożonymi parametrami tego świadka syntetycznego. Ich zmiana tworzy nową wersję i wymaga nowego niezależnego testu.

## Dlaczego nie stosujemy pełnego FFT jako decyzji

Widmo może wykryć częstotliwość, lecz samo nie rozstrzyga:

- czy kolejność komórek jest konieczna;
- czy relacja przenosi się na holdout;
- czy dwie twarze nie zapadły się;
- czy istnieje naturalny transport;
- czy częstość jest niezależna od istniejącej kraty.

Dlatego harmoniczne dopasowanie jest tylko generatorem kandydata. Decyzja należy do całego certyfikatu relacyjnego.

## Złożoność

Dla `N` komórek, `D` cech, `F` punktów siatki częstości i `K` kolejnych komponentów dominujący koszt jest w przybliżeniu:

\[
O(KFND).
\]

Kod nie wymaga NumPy ani uczenia gradientowego. Ciężkie światy są izolowane w osobnych procesach dla powtarzalności.
