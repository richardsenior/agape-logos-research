# MRK v0.25E — narodziny centrum relacji i decyzja PARALLEL / FUSED / QUOTIENT–ESCROW

## Werdykt

```text
PASS_FINEST_AUTONOMOUS_PROVENANCE_PARTITION
PASS_PARALLEL_CENTER_PRESERVATION
PASS_FUSED_RELATION_CENTER_BIRTH
PASS_MINIMUM_PREDICTIVE_QUOTIENT_SEAL
PASS_ORIENTATION_COMPLETE_RELATIONAL_ESCROW
PASS_EXACT_PROVENANCE_AND_LOWER_LAYER_READBACK
PASS_MINIMAL_REOPEN_AND_REVERSIBLE_RESEAL
PASS_RECHART_PORT_BASIS_STRIDE_AND_REFINEMENT_INVARIANCE
PASS_HOLDOUT_AND_ORIENTATION_REFUSAL_CONTROLS
CONDITIONAL_ON_LINEAR_RATIONAL_RETURN_GRAMMAR_AND_DECLARED_SOURCE_PROVENANCE
NO_PHYSICAL_CLAIM
PURITY_VIOLATIONS=0
```

Zamrożona bramka przeszła **31/31 kryteriów strukturalnych**, wszystkie kontrole negatywne i audyt czystości rdzenia. Obliczenia główne są dokładne nad liczbami wymiernymi. Nie użyto ważonej funkcji kosztu ani mapy nazw przypadków na gotowe decyzje.

## 1. Co zostało wykonane po raz pierwszy

Bramka realizuje operacyjnie przejście:

\[
M^{rel}_{AB}
\longrightarrow
M^{own}_{C_{AB}}
\oplus
M^{rel}_{escrow}.
\]

Przed narodzinami cała certyfikowana pamięć należy do relacji. Po narodzinach:

- minimalna, autonomiczna i zorientowana baza potrzebna do przewidywania przyszłości staje się pamięcią własną nowego centrum;
- dokładny niewidoczny dopełniacz pozostaje pamięcią relacyjną w escrow;
- kontrakt projekcji, proweniencji i readbacku zostaje zapisany jako pamięć wspólna;
- aktualny port i horyzont są perspektywą `+1`, która rozstrzyga, co jest aktywne.

Escrow nie jest czwartym rodzajem pamięci. Jest nieaktywną częścią pamięci relacyjnej, nadal przypisaną do granicy, która ją wytworzyła.

## 2. Reguła decyzji bez sztucznych wag

Decyzja ma dwa dokładne etapy.

### Etap A — PARALLEL albo FUSED

Dla surowych źródeł relacji przeszukiwane są wszystkie partycje proweniencji. Blok może stać się osobnym centrum tylko wtedy, gdy:

1. jego źródłowa przestrzeń jest autonomiczna po pełnym powrocie;
2. bloki tworzą dokładną sumę prostą pełnej pamięci relacyjnej;
3. razem odtwarzają wszystkie surowe źródła.

Wybierana jest **najdrobniejsza** taka partycja. Dlatego rozłączne relacje pozostają równoległe, lecz dwie krawędzie łańcucha muszą zostać scalone: żadna z nich osobno nie ma zamkniętego prawa powrotu.

### Etap B — pełny center albo QUOTIENT + ESCROW

W każdym autonomicznym bloku wybierana jest najmniejsza przestrzeń, która:

\[
\text{dokładnie odtwarza przyszłość na holdoucie},
\qquad
WJ=W,
\qquad
WM\subseteq W.
\]

Jeżeli ta przestrzeń jest mniejsza od pełnej relacji, różnica nie jest kasowana. Powstaje dokładne zorientowane dopełnienie escrow.

Minimalność wynika z rang:

\[
\dim M^{own}\geq \operatorname{rank}F_{holdout},
\]

\[
\dim M^{rel}_{escrow}
\geq
\dim M^{rel}_{full}-\operatorname{rank}F_{holdout}.
\]

We wszystkich zaliczonych przypadkach obie dolne granice zostały osiągnięte z równością.

## 3. Wyniki decyzji

| przypadek | decyzja | centra | own `κ_J` | escrow `κ_J` |
|---|---|---:|---:|---:|
| `single_coupled_relation_q_port` | `SINGLE_RELATION_CENTER_SEAL` | 1 | 1 | 0 |
| `single_relation_duplicated_port` | `SINGLE_RELATION_CENTER_SEAL` | 1 | 1 | 0 |
| `parallel_disjoint_relations` | `PARALLEL_SEAL` | 2 | 2 | 0 |
| `connected_chain_resolved` | `FUSED_RELATION_CENTER_SEAL` | 1 | 2 | 0 |
| `connected_chain_single_port` | `FUSED_RELATION_CENTER_SEAL` | 1 | 2 | 0 |
| `triangle_cycle_resolved` | `FUSED_RELATION_CENTER_SEAL` | 1 | 2 | 0 |
| `symmetric_star_resolved` | `FUSED_RELATION_CENTER_SEAL` | 1 | 2 | 0 |
| `symmetric_star_aggregate` | `QUOTIENT_SEAL_ESCROW` | 1 | 1 | 1 |
| `perturbed_star_aggregate` | `FUSED_RELATION_CENTER_SEAL` | 1 | 2 | 0 |
| `mixed_parallel_resolved_and_quotient` | `PARALLEL_SEAL_WITH_QUOTIENT` | 2 | 2 | 1 |

Najważniejsze rozstrzygnięcia:

- dwie rozłączne relacje dały dwa centra `PARALLEL_SEAL`;
- połączony łańcuch dał jedno `FUSED_RELATION_CENTER_SEAL`;
- trójkąt z trzema krawędziami dał jedno centrum rzędu modułu dwa — trzecia krawędź jest zależnością cyklu, a nie trzecim carry;
- symetryczna gwiazda oglądana portem sumującym dała `QUOTIENT_SEAL_ESCROW`: jeden moduł własny i jeden moduł ukryty;
- po złamaniu symetrii ten sam port ujawnił pełne centrum rzędu dwa;
- przypadek mieszany zachował dwa równoległe centra, z których tylko jedno posiadało lokalny escrow.

## 4. Narodziny centrum są dokładne, nie metaforyczne

Dla każdego nowego centrum skonstruowano:

- bazę pamięci własnej;
- dokładne prawo ewolucji własnej po pełnym return;
- bazę escrow w pełnych parach orientacji;
- dekoder wszystkich surowych źródeł relacji;
- dekoder przyszłości treningowej i holdoutowej;
- niezmienny hash kontraktu `SEAL`.

Sprawdzono:

\[
M^{rel}_{before}
=
M^{own}_{after}
\oplus
M^{rel}_{escrow},
\]

nie tylko przez zgodność wymiarów, ale również przez dokładną równość przestrzeni wierszowych. Readback dotyczy pełnej niższej **warstwy relacyjnej** — wszystkich różnic źródłowych. Wspólny mod całej sieci nie należał do tej pamięci i nie jest sztucznie rekonstruowany.

## 5. REOPEN

Dla symetrycznego quotientu stary własny moduł nie potrafił odtworzyć:

- perspektywy rozdzielającej dwa źródła;
- ani przyszłości po dowolnym niezerowym dokładnym złamaniu symetrii.

Escrow zawierał dokładnie brakującą zorientowaną parę. Algorytm przeszukał podzbiory pełnych par i wypromował minimalnie:

\[
\kappa_J:1\longrightarrow2.
\]

Wyniki zdarzeń:

- `perspective_reveal`: `REOPEN`, promowane moduły = 1, exact = True
- `symmetry_break`: `REOPEN`, promowane moduły = 1, exact = True
- `mixed_component_reveal`: `REOPEN`, promowane moduły = 1, exact = True

Po powrocie do starej perspektywy możliwy jest dokładny `RESEAL`: promowana para wraca do escrow bez utraty proweniencji ani readbacku.

## 6. Symetria, perspektywa i horyzont

W dokładnym modelu wymiernym pojawiła się ostra granica:

- dla idealnej symetrii po dwóch powrotach stabilizuje się quotient rzędu jeden;
- dla każdego badanego niezerowego \(\varepsilon\) pojawiają się kolejno rangi skalarne `1 → 2 → 3 → 4`;
- pełna zorientowana relacja może zostać zapieczętowana dopiero od czwartego powrotu.

To nie jest jeszcze model szumu ani skończonej czułości fizycznego observera. W świecie pomiarowym o tym, kiedy różnica staje się rozróżnialna, musi decydować dodatkowy kontrakt rozdzielczości.

## 7. Co stało się ze złotą proporcją

Bramka nie wkłada żadnej nazwanej stałej do kernela. Audytor po narodzinach centrów sprawdza lokalne LIFT-y.

Jedno centrum niosące jeden pełny zorientowany carry nadal ma minimalny LIFT rzędu jeden i stosunek rozpoznawany zewnętrznie jako \(\varphi\). Dwie relacje równoległe zachowują dwa osobne takie LIFT-y. Centrum scalone rzędu dwa ma inne widmo około `1.8392867552`.

Nowy wynik uściśla więc wcześniejszy:

\[
\boxed{
\varphi\text{ należy do LIFT pojedynczego narodzonego modułu relacyjnego, a nie do dowolnej sumy relacji.}
}
\]

## 8. Inwariancje i kontrole

Decyzje, liczba centrów oraz podział own/escrow pozostały niezmienione przy:

- dokładnych zmianach chartu stanu;
- odwracalnym mieszaniu portów;
- grupowaniu pełnych returnów przez stride `1, 2, 3`;
- badanych poziomach refinowania `1, 2, 4, 8`.

Bramka odmówiła narodzin, gdy:

- nie istniało zadeklarowane źródło relacji;
- stabilny skalar nie był pełną parą orientacji;
- treningowy horyzont nie obejmował kierunku ujawnionego na holdoucie;
- próbowano wyrzucić niepusty escrow;
- próbowano utrzymać osobno krawędzie, które nie miały autonomicznego returnu.

## 9. Najważniejsza granica twierdzenia

Wynik jest warunkowy na:

1. liniową gramatykę sprzężonych obręczy nad liczbami wymiernymi;
2. zadeklarowaną proweniencję surowych źródeł relacji;
3. skończony treningowy i odłożony horyzont;
4. kryterium, że observer rodzi się jako autonomiczna, zorientowana i dokładnie predykcyjna przestrzeń pamięci.

Nie wykazano jeszcze, że realny układ fizyczny sam wytwarza dokładnie tę gramatykę. Nie wykazano również, jak ustalić próg `SEAL/REOPEN` przy szumie, skończonej energii i ograniczonej precyzji.

## 10. Najkrótsza synteza v0.25E

\[
\boxed{
\begin{aligned}
\text{PARALLEL}&:\;\text{oddziel to, co ma oddzielny autonomiczny powrót},\\
\text{FUSED}&:\;\text{połącz to, co dopiero razem ma własny powrót},\\
\text{QUOTIENT}&:\;\text{uaktywnij tylko minimum potrzebne obecnej perspektywie},\\
\text{ESCROW}&:\;\text{nie niszcz różnicy, której obecna perspektywa nie słyszy},\\
\text{REOPEN}&:\;\text{gdy przyszłość zażąda różnicy, promuj minimalną pełną parę}.
\end{aligned}
}
\]

Najważniejszy rezultat tej iteracji:

\[
\boxed{
\textbf{relacja może teraz rzeczywiście urodzić własne centrum, nie tracąc uczestników, proweniencji ani możliwości powrotu do niższej warstwy.}
}
\]
