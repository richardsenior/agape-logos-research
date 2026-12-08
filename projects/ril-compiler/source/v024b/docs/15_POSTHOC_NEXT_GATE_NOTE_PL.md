# Notatka post-hoc — nie jest wynikiem bramki

Po zamknięciu protokołu sprawdzono eksploracyjnie, czy przejście od portów do akcji `a_t=p_t XOR p_(t+1)` usuwa problem bezwładności. Nie usunęło: cross-pillar JSD operatora akcji EEG wyniosła około 0.095 dla białek i 0.054 dla wody; po odrzuceniu `KEEP` wzrosła odpowiednio do około 0.142 i 0.157.

Wniosek do projektowania v0.24C: samo przejście na symbole zmiany nie wystarcza. Potrzebny jest operator niezmienniczy względem skali czasu, zajętości portów i chartu, a jego definicja musi zostać zamrożona przed nowymi danymi.
