# Zakres twierdzenia „bez globalnego katalogu”

## Warstwa v0.25I

Kod podejmujący decyzje peer-to-peer (`peer_atlas.py`, `peer_witness.py`, `endogenous_trust.py`, `p2p_experiment.py`) nie otrzymuje:

- wspólnej listy kandydackich światów;
- wspólnego identyfikatora hipotezy;
- centralnego posterioru;
- grafu zaufania źródeł;
- listy autoryzowanych źródeł.

Każde centrum utrzymuje lokalny wypukły przekrój w swoim charcie. Wspólny obiekt powstaje jako germ zgodnych lokalnych sekcji, połączonych dokładnymi przejściami atlasu.

## Anchor v0.25H

Pakiet zachowuje poprzednią bramkę v0.25H jako osobny test regresyjny. Jej historyczna konfiguracja zawiera centralny katalog, ponieważ taki był zakres tamtej bramki. v0.25I nie korzysta z tego katalogu w swojej kampanii peer-to-peer.

Dlatego poprawna interpretacja brzmi:

\[
\boxed{
\text{brak globalnego katalogu w nowej warstwie decyzyjnej v0.25I}
}
\]

Nie należy interpretować tego jako stwierdzenia, że w całym archiwum pakietu nie występuje historyczny katalog anchora.

## Audit harness

Generator testowy zna lokalne trajektorie centrów, aby emitować ich późniejsze bezpośrednie returny. Ta wiedza jest własnością warstwy audytu, a nie wspólnym katalogiem dostępnym centrom. Runtime centrum otrzymuje tylko własny return i publiczny świadek peer.
