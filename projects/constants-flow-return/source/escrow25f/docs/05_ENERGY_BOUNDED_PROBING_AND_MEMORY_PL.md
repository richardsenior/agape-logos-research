# Ograniczona energia sondowania i pamięci

Dwie ortonormalne sondy o amplitudzie `a` kosztują:

\[
E_{probe}=2a^2.
\]

Sekwencja sond jest zatrzymywana, gdy kolejny krok przekroczyłby budżet. Nierozstrzygnięcie przy wyczerpaniu zasobu nie jest fałszywym `SEAL`; stan pozostaje w escrow jako `ENERGY_LIMITED`.

Aktywacja pamięci jest osobnym twardym warunkiem:

\[
E_{memory}=E_{activation}+E_{maintenance\ reserve}.
\]

Bramka nie dodaje błędu predykcji i energii za pomocą dobranych wag. Relacja może być rozpoznana, a mimo to pozostać w escrow, jeśli aktywne podtrzymanie nie jest wykonalne.
