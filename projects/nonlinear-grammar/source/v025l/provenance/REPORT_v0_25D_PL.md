# MRK v0.25D — sprzężone powroty, obserwowalność relacji i endogeniczny rząd modułu carry

## Werdykt

```text
PASS_PRIMITIVE_GENERATED_RETURN_MONODROMY
PASS_EXACT_SCALAR_PREDICTIVE_RANK
PASS_ORIENTATION_CLOSED_CARRY_MODULE
PASS_ONE_ACTIVE_RELATION_AS_ONE_ORIENTED_CARRY
PASS_PARALLEL_VS_FUSED_ARCHITECTURE
PASS_SYMMETRY_QUOTIENT_AND_PERTURBATIVE_REVEAL
PASS_HORIZON_REFINEMENT_RECHART_AND_STRIDE_CONTROLS
PASS_NONLINEAR_LOCAL_STATE_DEPENDENCE_DIAGNOSTIC
CONDITIONAL_ON_FROZEN_LOCAL_RETURN_GRAMMAR
NO_PHYSICAL_CLAIM
PURITY_VIOLATIONS=0
```

Bramka przeszła wszystkie zamrożone kryteria strukturalne. Główna część liniowa jest liczona dokładnie nad liczbami wymiernymi. Sonda nieliniowa jest jawnym diagnostycznym odczytem stycznej w `float64`, sprawdzonym przy trzech ogólnych tolerancjach numerycznych; nie jest częścią dokładnego twierdzenia.

## 1. Co zostało usunięte względem v0.25C

W konfiguracji nie ma gotowych macierzy przejścia ani odczytu. Każda sieć jest opisana wyłącznie przez:

- liczbę zorientowanych obręczy;
- lokalne krawędzie i wymierne siły sprzężenia;
- porty perspektywy;
- horyzonty treningowe i odłożone.

Nagie ćwierćdomknięcie powstaje z trzech lokalnych ścinań:

\[
J=Q(-1)P(1)Q(-1),\qquad J^2=-I,\qquad J^4=I.
\]

Po każdym mikrokroku działa relacyjny impuls:

\[
p_i\leftarrow p_i+g(q_j-q_i),\qquad
p_j\leftarrow p_j-g(q_j-q_i).
\]

Mapa od pełnego powrotu do pełnego powrotu jest dopiero **wytwarzana przez wykonanie tej gramatyki**. Audyt potwierdził dla wszystkich sieci:

\[
\det M=1,
\qquad
M^T\Omega M=\Omega.
\]

Czyli surowa dynamika nie traci atomów stanu i zachowuje orientowaną strukturę sprzężoną.

## 2. Najważniejsza korekta: rząd skalarny nie jest jeszcze liczbą carry

Observer zbiera mapę przyszłości po kolejnych pełnych windingach:

\[
F_H=
\begin{bmatrix}
CM\\
CM^2\\
\vdots\\
CM^H
\end{bmatrix},
\]

przy czym `M` i `C` nie są wejściem protokołu — są rekonstruowane z działania prymitywów oraz portów.

Najpierw liczony jest dokładny rząd skalarny:

\[
r_H=\operatorname{rank}_\mathbb{Q}F_H.
\]

Dopiero potem sprawdzane jest, czy przestrzeń przyszłych rozróżnień jest domknięta przez lokalną orientację:

\[
W_HJ=W_H.
\]

Jeżeli tak i `r_H` jest parzyste, relacyjny carry jest modułem nad zorientowaną parą:

\[
\boxed{\kappa_J=\frac{r_H}2}.
\]

To rozstrzyga pozorny konflikt z v0.25C. Jedna aktywna relacja dała:

\[
r_1=1,
\qquad
r_2=2,
\qquad
\kappa_J=1.
\]

Pierwszy odczyt widzi tylko jedną projekcję. Po drugim pełnym powrocie pojawia się jej sprzężony partner i dopiero wtedy można certyfikować **jeden zorientowany carry**.

## 3. Wyniki wszystkich głównych sieci

| sieć | krawędzie | porty | rząd skalarny | rząd modułu `J` | pojemność grafu | architektura |
|---|---:|---:|---:|---:|---:|---|
| `single_coupled_relation_q_port` | 1 | 1 | 2 | 1 | 1 | `single_resolved` |
| `single_relation_duplicated_port` | 1 | 2 | 2 | 1 | 1 | `single_resolved` |
| `parallel_disjoint_relations` | 2 | 2 | 4 | 2 | 2 | `parallel_resolved` |
| `connected_chain_resolved` | 2 | 2 | 4 | 2 | 2 | `fused_resolved` |
| `connected_chain_single_port` | 2 | 1 | 4 | 2 | 2 | `fused_resolved` |
| `triangle_cycle_resolved` | 3 | 3 | 4 | 2 | 2 | `fused_resolved` |
| `symmetric_star_resolved` | 2 | 2 | 4 | 2 | 2 | `fused_resolved` |
| `symmetric_star_aggregate` | 2 | 1 | 2 | 1 | 2 | `fused_quotient` |
| `perturbed_star_aggregate` | 2 | 1 | 4 | 2 | 2 | `fused_resolved` |

Dla generycznie obserwowalnej składowej grafu uzyskano:

\[
\boxed{r=2(N-c),\qquad \kappa_J=N-c},
\]

gdzie `N` jest liczbą obręczy, a `c` liczbą składowych spójności. Jest to wynik tej zamrożonej, liniowej i symplektycznej gramatyki — nie twierdzenie o każdej możliwej relacji MRK.

Trójkąt ma trzy surowe krawędzie, ale tylko:

\[
\kappa_J=2.
\]

Jedna krawędź cyklu jest relacyjnie zależna od dwóch pozostałych. Liczba krawędzi nie jest więc liczbą carry.

## 4. Ten sam całkowity rząd nie oznacza tej samej całości

Sieci równoległa i łańcuchowa mają ten sam całkowity rząd:

\[
\kappa_J=2.
\]

Jednak ich macierze zależności są różne.

### Dwie relacje rozłączne

\[
D_\parallel=
\begin{pmatrix}1&0\\0&1\end{pmatrix}.
\]

Powstają dwa komponenty pamięci relacyjnej. Minimalna architektura zachowuje dwa równoległe LIFT-y rzędu jeden.

### Łańcuch sprzężony

\[
D_\mathrm{chain}=
\begin{pmatrix}1&1\\1&1\end{pmatrix}.
\]

Źródła wpływają wzajemnie na swoje przyszłe porty. Minimalna baza predykcyjna jest jedna, ale ma rząd modułu dwa. To jest kandydat na jedno nowe centrum relacji.

Stąd uściślone prawo:

\[
\boxed{
\text{rząd modułu}
+\text{komponenty zależności}
+\text{zachowanie proweniencji}
\Rightarrow
\text{architektura LIFT}
}.
\]

## 5. Co stało się ze złotą

Złota nie zniknęła po pojawieniu się dwóch skalarnych kierunków. Jeden zorientowany carry jest jednym elementem modułu, mimo że ma dwie sprzężone współrzędne.

Dla:

\[
\kappa_J=1
\]

minimalny source-once LIFT pozostaje:

\[
T_1=\begin{pmatrix}1&1\\1&0\end{pmatrix},
\]

a audytor rozpoznał:

\[
\rho(T_1)=1.618033988749895.
\]

Dla dwóch relacji rozłącznych występują **dwa osobne takie widma**. Dla jednego centrum scalonego o rzędzie modułu dwa minimalny LIFT ma dominujący stosunek:

\[
\rho(T_2)=1.839286755214161.
\]

Nie należy więc zastępować dwóch równoległych złotych gałęzi jednym widmem rzędu dwa tylko dlatego, że suma wymiarów jest taka sama.

## 6. Perspektywa i symetria naprawdę zmieniają widoczny rząd

Równoramienna gwiazda ma topologiczną pojemność:

\[
\kappa_\mathrm{top}=2.
\]

Przy dwóch rozdzielonych portach observer odzyskuje pełną pojemność:

\[
\kappa_J=2.
\]

Przy jednym porcie agregującym i równych sprzężeniach widzi tylko symetryczny iloraz:

\[
\kappa_J=1.
\]

Po zmianie jednego lokalnego sprzężenia, bez dodania drugiego portu, różne sygnatury czasowe ujawniają ukryty kierunek:

\[
1\rightarrow2\rightarrow3\rightarrow4
\]

w rzędzie skalarnym, a końcowo:

\[
\kappa_J=2.
\]

To jest konkretny przykład:

\[
\boxed{\kappa_J=\kappa_J(\mathsf P,H,\text{symetria},\text{topologia})}.
\]

## 7. Horyzont jest częścią observera

Dla łańcucha obserwowanego z jednego lokalnego portu krzywa wyniosła:

```text
1 → 2 → 3 → 4 → 4 → 4 → 4 → 4
```

Pełna relacja stała się widoczna dopiero po czterech powrotach. Kontrola czterowęzłowa dawała na treningu rząd `5`, ale na holdoucie `6`. Bramka odmówiła zamrożenia:

```text
training_rank_not_stable;new_future_direction_on_holdout;training_statistic_cannot_reconstruct_holdout
```

To chroni MRK przed uznaniem krótkiej perspektywy za pełny wymiar relacji.

## 8. Stabilny skalar może być fałszywym carry

Niesprzężona para oglądana tylko przez `q` dawała stabilnie:

\[
r_H=1.
\]

Jednak przestrzeń wierszy nie była domknięta przez `J`. Dlatego:

\[
\kappa_J\text{ nie została zdefiniowana}.
\]

Wniosek jest ważny dla dalszego jądra:

\[
\boxed{
\text{rank one w jednej projekcji}
\neq
\text{jeden pełny carry relacyjny}
}.
\]

Carry można zapieczętować dopiero po odzyskaniu jego orientowanego partnera albo po jawnym wykazaniu, że drugi kierunek został legalnie przekazany do innego miejsca pamięci.

## 9. Nieliniowa sonda lokalna

| punkt lokalny | rząd skalarny przy `H=2` | rząd po dołączeniu obrazu przez `J` | domknięcie przez `J` | rząd modułu |
|---|---:|---:|---|---:|
| `symmetric_zero` | 1 | 2 | nie | — |
| `off_center_q` | 2 | 2 | tak | 1 |
| `off_center_p` | 2 | 2 | tak | 1 |

W dokładnie symetrycznym punkcie liniaryzacja widzi jeden skalar, ale nie pełny moduł. Po odsunięciu od centrum drugi kierunek staje się lokalnie aktywny i przy `H=2` powstaje jeden pełny carry zorientowany.

To sugeruje, że w nieliniowym MRK rząd powinien być zapisywany lokalnie:

\[
\kappa_J=\kappa_J(x,\mathsf P,H,n).
\]

Ta część jest diagnostyczna numerycznie, nie dokładnym twierdzeniem wymiernym.

## 10. Refinowanie i zmiana kroku odczytu

Nagie ćwierćdomknięcie pozostaje dokładnie takie samo na każdym poziomie podziału. Sprzężenie jest coraz gęściej przeplatane z lokalnym przepływem. Rząd modułu pozostał niezmienny, a kolejne monodromie zbliżały się do siebie:

- `single_coupled_relation_q_port`: rząd modułu `1, 1, 1, 1`; kolejne odległości monodromii `0.129734, 0.0498947, 0.0224921`.
- `connected_chain_resolved`: rząd modułu `2, 2, 2, 2`; kolejne odległości monodromii `0.428362, 0.127422, 0.0457101`.

Próbkowanie co `1`, `2` i `3` pełne powroty również zachowało certyfikowany rząd wszystkich sieci głównych. Poprawne przemapowanie chartu zachowało jednocześnie rząd i warunek domknięcia przez przetransportowane `J`.

## 11. Znaczenie dla pamięci `3+1`

Stan nadal ma trzy miejsca pamięci i jedną perspektywę:

\[
\mathfrak X=
(\mathsf P\mid M^\Omega,M^{own},M^{rel}).
\]

Nowy wynik nie dodaje kolejnego rodzaju pamięci. Uściśla strukturę włókna:

\[
M^{rel}
\text{ jest lokalnym modułem zorientowanych carry rzędu }\kappa_J.
\]

Dla relacji, która staje się observerem:

\[
M^{rel}_{AB}
\longrightarrow
M^{own}_{C_{AB}}
\]

należy przenieść nie dowolny zestaw skalarów, lecz minimalną, domkniętą przez orientację bazę przyszłości. Jeśli baza rozdziela się na niezależne komponenty zależności, nie wolno automatycznie scalać ich w jedno centrum.

## 12. Granica twierdzenia

Bramka wykazała, że w zamrożonej gramatyce sprzężonych obręczy:

1. monodromia relacji może zostać wytworzona bez gotowych macierzy domen;
2. skalarny rząd przyszłości jest dokładnie mierzalny z surowych śladów;
3. pełny carry wymaga domknięcia przestrzeni predykcyjnej przez `J`;
4. jedna aktywna relacja jest jednym carry jako moduł, choć ma dwie współrzędne skalarne;
5. topologia zależności rozróżnia relacje równoległe od centrum scalonego;
6. perspektywa, symetria i horyzont mogą zmienić widoczny rząd;
7. rank-one LIFT zachowuje złote widmo na poziomie zorientowanego obiektu.

Nie wykazano, że:

- ta lokalna gramatyka jest prawem fizycznym;
- każda relacja ma strukturę symplektyczną;
- wybrane wymierne sprzężenia są stałymi natury;
- centrum scalone jest zawsze lepsze od pamięci równoległej;
- reguła SEAL/LIFT potrafi już sama zdecydować o narodzinach observera;
- rząd pozostaje skończony przy dowolnie długim horyzoncie.

## 13. Następna właściwa bramka v0.25E

Najbliższe sztuczne miejsce nie leży już w pomiarze `k`, lecz w decyzji architektonicznej. v0.25D potrafi powiedzieć, czy przyszłość dzieli się na komponenty równoległe, czy jest sprzężona. Nie wykonuje jeszcze samodzielnie operacji:

\[
\text{relacja}
\rightarrow
\text{SEAL}
\rightarrow
\text{własne centrum}
\rightarrow
\text{LIFT}.
\]

Następna bramka powinna porównać trzy kandydatury:

1. pozostawienie źródeł jako relacji równoległych;
2. utworzenie jednego centrum scalonego;
3. utworzenie ilorazu perspektywy z zachowanym escrow ukrytych kierunków.

Decyzja powinna minimalizować pamięć bez utraty przyszłości, proweniencji i możliwości `REOPEN`.

Robocza nazwa:

```text
MRK_ENDOGENOUS_RELATION_CENTER_BIRTH
AND_PARALLEL_FUSED_QUOTIENT_SEAL_DECISION_v0.25E
```

## 14. Najkrótsza synteza

\[
\boxed{
\begin{aligned}
&r_\mathrm{scalar} &&\text{liczy widoczne współrzędne przyszłości,}\\
&\kappa_J &&\text{liczy pełne zorientowane carry,}\\
&\kappa_\mathrm{top} &&\text{określa pojemność relacyjnej topologii,}\\
&D &&\text{rozstrzyga, czy carry są równoległe, scalone czy ilorazowane.}
\end{aligned}
}
\]

Najważniejszy wynik:

\[
\boxed{
\textbf{jedna relacja nie jest jednym skalarem; jest jednym zorientowanym carry,}
\quad
r=2,\ \kappa_J=1.
}
\]

To pozwala zachować złotą jako widmo minimalnego LIFT jednej relacji, a jednocześnie nie gubić jej sprzężonej, orientowanej natury.
