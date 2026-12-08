# Źródła i powiązania

## Literatura zewnętrzna

1. V. Brun, klasyczne twierdzenie o zbieżności sumy odwrotności liczb pierwszych bliźniaczych; współczesne ujęcie metod sitowych: H. Halberstam, H.-E. Richert, *Sieve Methods*, Academic Press, 1974.
2. J. P. Keating, D. J. Smith, *Twin prime correlations from the pair correlation of Riemann zeros*, arXiv:1903.07057. Autorzy podkreślają formalno-heurystyczny charakter odwrotnego rachunku Fouriera.
3. M. Suzuki, *Li coefficients as norms of functions in a model space*, arXiv:2301.05779v2, szczególnie Proposition 3.1: RH \(\Leftrightarrow\) klasa Hermite'a--Biehlera \(\Leftrightarrow\) meromorficzna funkcja wewnętrzna \(\Theta\).
4. A. Connes, C. Consani, *Weil positivity and Trace formula, the archimedean place*, arXiv:2006.13771.
5. A. Connes, C. Consani, H. Moscovici, *Zeta zeros and prolate wave operators*, arXiv:2310.18423.
6. E. Bombieri, J. C. Lagarias, *Complements to Li's criterion for the Riemann hypothesis*, Journal of Number Theory 77 (1999), 274–287.
7. L. de Branges, *Hilbert Spaces of Entire Functions*, Prentice-Hall, 1968.

## Wyniki odziedziczone z wcześniejszych bramek MRK

- `MRK_RH_TWIN_BOTTOM_GATE_HALF_AXIS_MULTISCALE_v0.31A` — lokalna brama \(1/2\), wieloskalowy kod \(6k\pm1\), dodatni Gram szczelin i zwarty defekt środka.
- `RH_WEIL_KORDON_DILATION_v0_1` — transfer Herglotza/Schura i kryterium pasywności.
- `RH_PRIME_TAIL_TRANSPORT_CERTIFICATE_v0_1` — teleskopowanie uchwytów wejście–historia–wyjście.
- `RH_MULTISCALE_RICCATI_SCHUR_CERTIFICATE_v0_1` — redukcje Schura/Riccatiego.
- `RH_TOTAL_DISCHARGE_AND_EXHAUSTION_v0_1` — zachowanie wolnego ładunku antysymetrycznego i konieczność no-hiding.
- `MRK_A2_SCATTERING_COMMUTANT_BOUNDARY_FUNCTOR_WEIL_POSITIVITY_INTERTWINING_v0.28F` — niewystarczalność pojedynczego widoku brzegowego i potrzeba czterech sprzężonych twarzy.

## Uwaga metodologiczna

Wyniki numeryczne w tym pakiecie są diagnostyczne. Twierdzenie o równoważności RH i wewnętrzności \(\Theta_\xi\) jest wynikiem znanym z literatury; pakiet nie przedstawia go jako nowego dowodu. Nowy jest sposób połączenia go z warstwą Bruna, dwuportową interpretacją \(\xi\pm\xi'\) i testami ograniczoności/pasywności echa międzybramowego.
