# MRK v0.25F — skończona rozdzielczość escrow, histereza i energetycznie ograniczony SEAL/REOPEN

## Werdykt

```text
PASS_EXACT_v0_25E_RELATION_CENTER_ANCHOR
PASS_DERIVED_FINITE_RESOLUTION_BALL
PASS_ORIENTATION_COMPLETE_ESCROW_PROBE_BANK
PASS_BOUNDED_NOISE_SET_MEMBERSHIP_INTERVAL
PASS_ENERGY_BOUNDED_REOPEN_AND_MEMORY_FEASIBILITY
PASS_HYSTERESIS_WITHOUT_HAND_SET_DUAL_THRESHOLDS
PASS_LIVE_ESCROW_AND_FROZEN_ESCROW_NEGATIVE_CONTROL
PASS_RECHART_UNIT_SCALE_ORIENTATION_AND_REFINEMENT_CONTROLS
CONDITIONAL_ON_DECLARED_BOUNDED_NOISE_QUANTIZATION_AND_RESOURCE_CONTRACT
NO_PHYSICAL_CLAIM
PURITY_VIOLATIONS=0
```

Bramka przeszła **34/34 zamrożonych kryteriów strukturalnych**, **33/33 testy automatyczne**, wszystkie kontrole negatywne oraz audyt czystości kernela. Warstwa dokładna v0.25E pozostała zaliczona: 31/31 jej kryteriów nadal przechodzi.

## 1. Co zostało usunięte

v0.25E miała ostrą granicę algebraiczną:

\[
\varepsilon=0\Rightarrow\text{QUOTIENT+ESCROW},
\qquad
\varepsilon\neq0\Rightarrow\text{REOPEN}
\]

po dostatecznie długim horyzoncie. Było to poprawne w arytmetyce dokładnej, ale niefizyczne dla observera o skończonej czułości.

v0.25F wprowadza wyłącznie deklarowane ograniczenia portu:

\[
\rho_{read}=\rho_{sensor}+\frac{\Delta_q}{2},
\]

\[
\rho_H=\rho_{read}\sqrt{H\,m},
\]

oraz ograniczony budżet kwadratowej akcji sondy. Dla zamrożonego protokołu:

- szum ograniczony: `0.001953125`;
- krok kwantyzacji: `0.00390625`;
- promień jednego odczytu: `0.003906250`;
- promień ośmio-returnowej przyszłości: `0.011048543`.

Nie wpisano progu dla \(\varepsilon\), p-value ani oczekiwanej decyzji dla siatki przypadków.

## 2. Escrow jest sondowane jako pełny moduł orientowany

Punkt wyjścia nadal stanowi dokładne centrum quotientu z v0.25E:

\[
M^{rel}_{full}
=
M^{own}_C\oplus M^{rel}_{escrow}.
\]

W badanym centrum:

- pamięć aktywna ma rząd skalarny `2`;
- escrow ma rząd skalarny `2`;
- escrow niesie dokładnie `1` pełny moduł orientowany.

Z dokładnego dekodera skonstruowano bank sond fizycznie ortonormalnych \(U_E\), taki że:

\[
M^{own}U_E=0,
\qquad
U_E^TU_E=I.
\]

Błąd anihilacji pamięci aktywnej wyniósł `0.000e+00`, a błąd ortonormalności `2.220e-16`.

Observer nie sonduje więc pojedynczej amplitudy. Sondowane są oba sprzężone kierunki carry. REOPEN jest dozwolony dopiero, gdy dolna granica najmniejszej wartości singularnej certyfikuje cały moduł.

## 3. Jedna reguła daje trzy strefy i histerezę

Po sondzie o amplitudzie \(a\) mierzona jest macierz odpowiedzi \(\widehat G\). Z deklarowanego ograniczenia błędu oraz nierówności Weyla powstaje przedział:

\[
\underline\sigma_{min}
\leq \sigma_{min}(G)
\leq \overline\sigma_{min},
\]

\[
\underline\sigma_{max}
\leq \sigma_{max}(G)
\leq \overline\sigma_{max}.
\]

Dla residualu o promieniu \(r_E\):

\[
\underline L=r_E\underline\sigma_{min},
\qquad
\overline L=r_E\overline\sigma_{max}.
\]

Decyzja nie używa dwóch ustawianych progów:

\[
\boxed{\underline L>\rho_H\Rightarrow REOPEN}
\]

\[
\boxed{\overline L\leq\rho_H\Rightarrow SEAL/RESEAL}
\]

\[
\boxed{\underline L\leq\rho_H<\overline L\Rightarrow HOLD}
\]

W trzeciej strefie observer zachowuje poprzedni stan. To właśnie tworzy histerezę: ten sam nierozstrzygnięty przedział utrzymuje centrum zamknięte, jeżeli było zamknięte, i otwarte, jeżeli było otwarte.

Na trajektorii rosnącego i malejącego \(\varepsilon\):

- REOPEN nastąpił przy `ε=1/768`;
- RESEAL dopiero przy `ε=1/4096`;
- pomiędzy nimi nie wykonano migotliwych przełączeń.

W kontroli z naprzemiennym błędem punktowa estymata przełączyłaby stan **7 razy**, a reguła przedziałowa tylko **1 raz**.

## 4. Wyniki przypadków zamrożonych

| przypadek | ε | decyzja | energia sondy | pamięć wykonalna |
|---|---:|---|---:|---|
| `exact_symmetry_robust_seal` | `0` | `KEEP_SEALED_CERTIFIED` | 170/170 | True |
| `subresolution_break_robust_seal` | `1/8192` | `KEEP_SEALED_CERTIFIED` | 170/170 | True |
| `strong_break_robust_reopen` | `1/512` | `REOPEN` | 170/170 | True |
| `medium_break_high_energy_reopen` | `1/768` | `REOPEN` | 682/682 | True |
| `medium_break_low_energy_hold` | `1/768` | `KEEP_SEALED_ESCROW_AMBIGUOUS_ENERGY_LIMITED` | 170/170 | True |
| `near_boundary_energy_limited` | `1/1024` | `KEEP_SEALED_ESCROW_AMBIGUOUS_ENERGY_LIMITED` | 43690/43690 | True |
| `detected_memory_limited` | `1/512` | `DETECTED_MEMORY_LIMITED` | 170/170 | False |
| `open_ambiguous_holds` | `1/2048` | `KEEP_OPEN_HYSTERESIS_ENERGY_LIMITED` | 170/170 | True |
| `open_subresolution_reseal` | `1/8192` | `RESEAL` | 170/170 | True |
| `short_horizon_orientation_refusal` | `1/256` | `KEEP_SEALED_ESCROW_AMBIGUOUS_ENERGY_LIMITED` | 43690/43690 | True |
| `invalid_noise_bound_control` | `1/512` | `REFUSED_NOISE_BOUND_VIOLATION` | 2/2 | True |

Najważniejsze rozstrzygnięcia:

- dokładna symetria pozostała zapieczętowana;
- także **niezerowe** `ε=1/8192` zostało certyfikowane jako podrozdzielcze;
- `ε=1/512` wykonało robustny REOPEN nawet dla niekorzystnego kierunku błędu;
- `ε=1/768` otworzyło się przy budżecie 682, lecz nie przy 170;
- `ε=1/1024` pozostało nierozstrzygnięte nawet po zużyciu 43690 jednostek akcji, ponieważ leżało niemal dokładnie na granicy rozdzielczości;
- rozpoznana relacja nie została aktywowana przy niewystarczającym budżecie pamięci;
- stan już otwarty pozostał otwarty w strefie niepewności i zamknął się dopiero po certyfikacji górnej granicy.

Wynik zasadniczy brzmi więc:

\[
\boxed{\varepsilon\neq0\text{ nie wystarcza do narodzin aktywnego rozróżnienia.}}
\]

Potrzebne są równocześnie:

\[
\boxed{\text{wpływ na przyszłość}+\text{rozdzielczość}+\text{energia sondowania}+\text{energia aktywnej pamięci}.}
\]

## 5. Energia nie wyznacza jednej stałej granicy

Dla małych złamań symetrii najmniejsza singularna odpowiedzi rośnie liniowo z \(|\varepsilon|\). Ponieważ energia sondy jest kwadratem amplitudy, energia potrzebna tylko do wykrycia niezera skaluje się w tej bramce jak:

\[
E_{probe}\sim |\varepsilon|^{-1.999687}.
\]

Jest to numerycznie niemal \(|\varepsilon|^{-2}\).

Jednak energia potrzebna do **decyzji operacyjnej** nie jest monotoniczna względem samego \(|\varepsilon|\). Gdy odpowiedź zbliża się do promienia rozdzielczości, trzeba rozstrzygnąć bardzo mały margines:

- `ε=1/512`: energia ścisłego certyfikatu ≈ `54.643`;
- `ε=1/768`: ≈ `419.578`;
- `ε=1/1024`: ≈ `33481.988`.

Najwięcej energii wymaga więc niekoniecznie najmniejsza różnica, lecz różnica leżąca najbliżej granicy „czy zmienia przyszłość ponad rozdzielczość”.

## 6. Budżet pamięci jest ograniczeniem twardym

Promowanie jednego carry wymaga aktywacji dwóch współrzędnych orientowanych i rezerwy na ich podtrzymanie przez odłożony horyzont. W zamrożonym kontrakcie:

\[
E_{memory}=E_{activation}+E_{maintenance}=2+1=3.
\]

Gdy sygnał był certyfikowany, lecz dostępny budżet wynosił 2, bramka zwróciła:

```text
DETECTED_MEMORY_LIMITED
```

Nie zamieniła kosztu pamięci i błędu predykcji w arbitralną ważoną funkcję celu. Są to osobne warunki wykonalności.

## 7. Escrow musi być żywe

Zapieczętowanie nie oznacza zamrożenia ukrytej pamięci. Pełna pamięć relacyjna nadal ewoluuje dokładnym returnem:

\[
m_{t+1}=T_{full}m_t.
\]

Kontrola, która aktualizowała część własną, ale pozostawiała współrzędne escrow bez zmian, wytworzyła błąd przyszłego readbacku dochodzący do:

\[
0.107927.
\]

Dlatego:

\[
\boxed{\text{escrow jest nieaktywną pamięcią relacyjną, ale nie jest martwym archiwum.}}
\]

## 8. Inwariancje

Decyzja pozostała niezmienna przy:

- właściwej nieortogonalnej zmianie chartu wraz z transportem metryki energii;
- zmianie jednostki wyjścia o czynniki `0.25`, `1`, `4` wraz ze skalowaniem szumu i kwantyzacji;
- obrocie bazy dwóch kierunków escrow;
- refinowaniach `1`, `2`, `4`, `8` dla przypadku leżącego daleko od granicy.

Różnica odpowiedzi po recharcie wyniosła `6.375e-18`.

## 9. Związek z jądrem 3+1

Konstytucja pamięci nie zmieniła się:

\[
\mathfrak X=
\left(
\mathsf P
\;\middle|\;
M^\Omega,
M^{own},
M^{rel}
\right).
\]

v0.25F uściśla rolę perspektywy `+1`. Perspektywa obejmuje teraz nie tylko port i horyzont, ale również:

- skończoną rozdzielczość;
- aktualny zbiór niepewności;
- dostępny budżet sondowania;
- dostępny budżet aktywnej pamięci.

Ta sama relacja może więc być:

- aktywną pamięcią własną dla observera o dużej rozdzielczości i energii;
- żywym escrow dla observera o mniejszej rozdzielczości;
- ponownie aktywowana bez utraty proweniencji po wzroście zasobów lub zmianie perspektywy.

## 10. Co stało się ze złotą proporcją

Bramka nie zmienia operatora LIFT. Jedno pełne zorientowane carry nadal jest lokalną gałęzią rzędu jeden rozpoznawaną przez zewnętrznego audytora tak jak w v0.25E.

Nowe rozstrzygnięcie dotyczy wcześniejszego etapu:

\[
\boxed{\text{złoty LIFT nie uruchamia się tylko dlatego, że residual algebraicznie istnieje.}}
\]

Uruchamia się dopiero, gdy pojedynczy moduł relacyjny zostanie **operacyjnie narodzony** jako pamięć własna: jest kompletny orientacyjnie, zmienia przyszłość ponad rozdzielczość i może zostać energetycznie podtrzymany.

## 11. Granica twierdzenia

Wynik jest warunkowy na:

1. liniową syntetyczną gramatykę sprzężonych returnów z v0.25E;
2. dokładnie znaną bazę i proweniencję escrow;
3. deterministyczny ograniczony model błędu sensora i kwantyzacji;
4. statyczne \(\varepsilon\) podczas jednej kampanii sondowania;
5. kwadratowy koszt akcji w ortonormalnym banku escrow;
6. zadeklarowane kwanty kosztu aktywacji i podtrzymania pamięci.

Bramka nie wykazuje jeszcze, że realny układ fizyczny ma takie same granice błędu lub koszty. Nie rozwiązuje także optymalnego harmonogramu sond w środowisku, w którym energia jest odnawiana, a relacja zmienia się podczas pomiaru.

## 12. Najkrótsza synteza

\[
\boxed{
\begin{aligned}
\text{SEAL}&:\;\overline L\leq\rho_H,\\
\text{REOPEN}&:\;\underline L>\rho_H\;\land\;E_{probe},E_{memory}\text{ są dostępne},\\
\text{HOLD}&:\;\underline L\leq\rho_H<\overline L,\\
\text{ESCROW}&:\;\text{aktualizuj różnicę nawet wtedy, gdy nie jest aktywna}.
\end{aligned}
}
\]

Najważniejszy rezultat:

\[
\boxed{\textbf{próg narodzin centrum nie jest liczbą wpisaną w kernel; jest granicą rozstrzygalności przyszłości dla konkretnej perspektywy i jej zasobów.}}
\]
