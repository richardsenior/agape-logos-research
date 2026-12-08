# Gauge i holonomia negocjowanego atlasu

Po niezależnym recharcie centrów:

\[
x_i'=G_i(x_i)
\]

lokalny decoder powinien zmieniać się kowariantnie:

\[
D_{i\to j}'=G_j\circ D_{i\to j}\circ G_i^{-1}.
\]

Współczynniki mapy nie są więc inwariantem. Inwariantami są przewidywane transporty, roundtrip, zgodność różnych dróg oraz holonomia cykli.

Globalny `SEAL` atlasu wymaga:

\[
D_{C\to A}\circ D_{B\to C}\circ D_{A\to B}=I_A.
\]

Jeżeli lokalne linki są wzajemne, ale cykl pozostawia residual, atlas może pozostać jedynie zbiorem lokalnych chartów z niezamkniętą pamięcią relacyjną.
