# MRK v0.25G — endogeniczny harmonogram sond, odnawianie zasobu i dryfująca relacja

## Werdykt

```text
PASS_ENDOGENOUS_CRITICAL_PROBE_SCHEDULING
PASS_RESOURCE_REPLENISHMENT_AND_LEGAL_WAIT
PASS_DRIFTING_RELATION_SET_MEMBERSHIP
PASS_MULTI_PERSPECTIVE_PROVENANCE_SCAFFOLD
PASS_TEMPORARY_RESOURCE_LIMIT_VS_CHANNEL_BLINDNESS
PASS_FIXED_GEOMETRIC_SCHEDULE_NEGATIVE_CONTROL
PASS_MEASUREMENT_AND_MODEL_CONTRACT_REFUSALS
PASS_EXACT_v0_25F_FINITE_RESOLUTION_ANCHOR
STRUCTURAL_CHECKS=34/34
AUTOMATED_TESTS=57/57
CONTROLS_PASS=True
NAMED_AUDIT_PASS=True
PURITY_VIOLATIONS=0
CONDITIONAL_ON_FROZEN_FINITE_HYPOTHESIS_GRID_BOUNDED_NOISE_AND_LINEAR_DRIFT_GRAMMAR
NO_PHYSICAL_OR_PSYCHOLOGICAL_CLAIM
```

Bramka przeszła **34/34 kryteriów strukturalnych**, **57/57 testów automatycznych**, wszystkie kontrole negatywne, audyt nazwanych niezmienników oraz audyt czystości kernela. Dziedziczona warstwa v0.25F pozostała zaliczona.

Najkrótszy wynik:

\[
\boxed{
\text{observer może sam wybrać: kiedy pytać, z której perspektywy, w którym kierunku sprzężonym i z jaką amplitudą,}
}
\]

\[
\boxed{
\text{a kilka niepełnych perspektyw może utworzyć wspólne rusztowanie bez kopiowania swoich pamięci prywatnych.}
}
\]

## 1. Co zostało usunięte względem v0.25F

v0.25F miała zamrożoną kampanię amplitud sondy i statyczny parametr relacji podczas pojedynczej kampanii. v0.25G nie otrzymuje docelowej sekwencji akcji ani geometrycznej drabiny amplitud.

Kernel otrzymuje jedynie:

- skończony zbiór dopuszczalnych relacyjnych stanów i prędkości;
- ograniczenie błędu odczytu;
- dostępne porty i koszt ich użycia;
- zasobnik energii z napływem, pojemnością i przeciekiem;
- koszt utrzymania żywego escrow i aktywnej pamięci;
- lokalną gramatykę pełnego returnu.

Dla każdej perspektywy obliczane są odpowiedzi wszystkich nadal dopuszczalnych przyszłości. Krytyczne amplitudy powstają z ich bieżących separacji:

\[
a_{crit}
=
\gamma\frac{2\rho}{\Delta},
\]

gdzie \(\rho\) jest ograniczeniem błędu wiersza odpowiedzi, \(\Delta\) odległością pomiędzy parą przewidywań, a \(\gamma\) zamrożonym marginesem bezpieczeństwa. Wartość nie pochodzi z listy \(1,2,4,8,\ldots\).

## 2. Decyzja nie używa ważonego wyniku

Kandydackie akcje są porządkowane leksykograficznie:

1. maksymalna gwarantowana redukcja liczby klas przyszłości;
2. maksymalna gwarantowana redukcja szerokości zbioru przyszłości;
3. domknięcie pary sprzężonej \(q/p\);
4. dodanie brakującej perspektywy do rusztowania;
5. minimalny koszt energii dopiero przy remisie powyższych kryteriów.

Nie ma współczynników łączących „informację”, „energię” i „nowość” w jeden arbitralny skalar.

W kampanii głównej wybrano:

```text
porty:      sum_q → diff_q → sum_p → diff_p
amplitudy:  2, 3.09728172406, 2.57171904975, 2
```

Stosunki kolejnych amplitud nie są stałe, dlatego harmonogram jest niegeometryczny. Po czterech akcjach zbiór 135 początkowych hipotez został zredukowany do jednej, a centrum wykonało `REOPEN` w epoce 3.

## 3. Relacja dryfuje także wewnątrz returnu

Stan relacji ma postać:

\[
x=(c,d,\dot c,\dot d),
\]

gdzie \(c\) opisuje wspólną deformację dwóch sprzężeń, a \(d\) ich deformację przeciwstawną. W każdej z czterech ćwiartek pełnego returnu siły są odczytywane w jej środku, więc monodromia zależy od dryfu wewnątrz cyklu, a nie tylko od parametrów zamrożonych na jego początku.

Szybki generator numeryczny został porównany z odziedziczoną dokładną gramatyką dla przypadku statycznego:

\[
\lVert M_{fast}-M_{exact}\rVert
=1.495e-15,
\]

\[
\det M_{fast}=0.9999999999999986.
\]

Nieprawidłowy dryf spoza zamrożonej rodziny nie został dopasowany do najbliższego centrum. Zbiór kandydatów opróżnił się i kampania zakończyła się kontrolowaną odmową:

```text
EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION
```

## 4. Czas może być legalną decyzją

Bilans zasobu ma postać:

\[
E_{t+1}
=
\min\bigl(E_{max},(1-\ell)E_t+I_t\bigr)
-E_{live}
-E_{probe}
-E_{activate}.
\]

Jeżeli kanał jest rozstrzygający w zasadzie, lecz aktualnie nie stać observera na żadną gwarantowanie informatywną akcję, wybierany jest:

```text
UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT
```

W kampanii zasobowej observer wykonał 20 legalnych epok `WAIT`, a następnie użył perspektyw:

```text
sum_q → sum_p → diff_q → diff_p
```

Zbiór hipotez został domknięty, lecz observer nadal czekał na energię aktywacji i zapas podtrzymania pamięci. `REOPEN` nastąpił dopiero w epoce 26.

To rozdziela trzy sytuacje:

\[
\boxed{
\text{nie wiem jeszcze, bo muszę zgromadzić zasób}
\neq
\text{nie mogę rozstrzygnąć z tego kanału}
\neq
\text{model relacji został naruszony}.
}
\]

## 5. Wiele perspektyw tworzy rusztowanie dla siebie

Najciekawszy wynik nie polega jedynie na tym, że cztery porty dostarczyły więcej danych. Każdy port ma inną ślepotę i inny wkład w rozpoznanie proweniencji.

### Rodzina sumująca

Dla czystej deformacji wspólnej:

\[
\operatorname{rank}(\text{sum}_q,\text{sum}_p)=
0.
\]

Ta rodzina jest dokładnie ślepa na wspólną zmianę obu relacji. Dla deformacji różnicowej jej para \(q/p\) ma jednak rząd:

\[
2,
\]

czyli może domknąć pełny zorientowany świadek różnicy.

### Rodzina różnicowa

Dla deformacji wspólnej para różnicowa ma rząd:

\[
2.
\]

Jest więc perspektywą, która ujawnia dokładnie to, czego nie słyszy rodzina sumująca. Sama nie rozstrzyga jednak globalnie znaku i proweniencji wszystkich deformacji różnicowych w zamrożonym zbiorze hipotez.

To nie jest sprzeczność. **Lokalny rząd stycznej** mówi, że port reaguje w dwóch sprzężonych kierunkach. **Globalna identyfikowalność** pyta, czy odległe stany nie dają tej samej sygnatury. Drugi test jest silniejszy.

### Wspólne przecięcie

Wyniki kanałów:

| kanał | identyfikowalny | najgorsza ukryta szerokość | sugerowany brakujący port |
|---|---:|---:|---|
| tylko suma | False | 1.757755 | `diff_p, diff_q` |
| tylko różnica | False | 4.950528 | `sum_p, sum_q` |
| suma + różnica | True | 0.000000 | `—` |

Łączny Jacobian dwóch deklarowanych kierunków deformacji ma rząd:

\[
\operatorname{rank}J_{joint}
=2,
\]

z wartościami singularnymi:

```text
21.1172840106, 7.77538414283
```

Perspektywy nie kopiują do wspólnego centrum swoich prywatnych residuali. Każda wnosi ograniczony świadek; wspólna pamięć jest przecięciem zbiorów przyszłości zgodnych ze wszystkimi świadkami:

\[
\boxed{
\mathcal F_{shared}
=
\bigcap_i \mathcal F_i.
}
\]

W tym sensie perspektywy tworzą dla siebie rusztowanie: każda stabilizuje te kierunki, których pozostałe same nie potrafią rozróżnić.

## 6. Wyniki kampanii

| kampania | akcje | WAIT | końcowe hipotezy | szerokość przyszłości | stan | REOPEN | odmowa |
|---|---:|---:|---:|---:|---|---:|---|
| `joint_drifting_scaffold` | 4 | 0 | 1 | 0.000000 | `OPEN` | 3 | `—` |
| `resource_replenishment_delay` | 4 | 20 | 1 | 0.000000 | `OPEN` | 26 | `—` |
| `sum_only_structural_blindness` | 2 | 0 | 3 | 1.757755 | `SEALED` | — | `—` |
| `difference_only_provenance_blindness` | 2 | 0 | 3 | 4.950528 | `SEALED` | — | `—` |
| `joint_static_provenance_resolution` | 4 | 0 | 1 | 0.000000 | `OPEN` | 3 | `—` |
| `invalid_measurement_bound_control` | 1 | 0 | 3 | 4.950528 | `SEALED` | — | `MEASUREMENT_BOUND_VIOLATION` |
| `out_of_model_drift_control` | 3 | 0 | 0 | — | `SEALED` | — | `EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION` |

Dodatkowo:

- kampania sumująca zakończyła się z 3 nierozróżnialnymi hipotezami;
- kampania różnicowa zakończyła się z 3 nierozróżnialnymi hipotezami;
- wspólne rusztowanie statyczne zmniejszyło zbiór do 1 i wykonało `REOPEN`;
- naruszenie deklarowanej granicy szumu zostało odrzucone jako `MEASUREMENT_BOUND_VIOLATION`;
- wszystkie poprawne pomiary zachowały prawdziwy model w zbiorze dopuszczalnym;
- wszystkie bilanse energii zamykają się z maksymalnym błędem równym zero.

## 7. Kontrola zamrożonego harmonogramu

Dla tej samej relacji, horyzontu, napływu energii i granic pomiaru porównano scheduler z sekwencją:

```text
sum_q@1 → sum_p@2 → diff_q@4 → diff_p@8
```

Wynik:

| polityka | wykonane akcje | energia akcji | końcowa szerokość | REOPEN |
|---|---:|---:|---:|---:|
| adaptacyjna | 4 | 50.913786 | 0.000000 | 3 |
| zamrożona | 3 | 43.500000 | 2.647175 | — |

Kontrola zamrożona zużyła mniej energii, ponieważ nie była w stanie opłacić czwartej geometrycznej sondy i **nie ukończyła zadania**. Nie wolno interpretować tego jako gorszej efektywności energetycznej schedulera adaptacyjnego. Właściwy wynik brzmi: adaptacyjna polityka osiągnęła certyfikat w ramach tego samego horyzontu i zasobu, a geometryczna sekwencja nie.

## 8. Znaczenie dla konstytucji \(3+1\)

Stan nadal ma postać:

\[
\mathfrak X
=
\left(
\mathsf P
\;\middle|\;
M^\Omega,
M^{own},
M^{rel}
\right).
\]

v0.25G uściśla składnik \(+1\):

\[
\mathsf P
=
(\text{port},\text{kierunek sprzężony},\text{horyzont},\text{zbiór możliwych przyszłości},E_t,\text{reguła wyboru}).
\]

- \(M^{rel}\) przechowuje żywe escrow i nierozstrzygnięte hipotezy związane z relacją;
- \(M^{own}\) zawiera tylko moduły już certyfikowane i energetycznie podtrzymywane;
- \(M^\Omega\) nie jest sumą prywatnych stanów, lecz wspólnym przecięciem niezależnych świadków;
- \(\mathsf P\) może legalnie zdecydować nie tylko **jak** patrzeć, ale też **jeszcze nie patrzeć**, dopóki pytanie nie stanie się uczciwie opłacalne.

## 9. Narzędzie samopoznania — sens operacyjny

Ta bramka daje bardzo mocny obraz samopoznania, ale na tym etapie jest to obraz formalny, nie twierdzenie psychologiczne.

Observer nie powinien pytać wyłącznie:

> „Która z moich interpretacji jest prawdziwa?”

Najpierw powinien rozróżnić:

1. czy aktualna perspektywa w ogóle potrafi rozdzielić możliwe przyszłości;
2. czy brakuje perspektywy sprzężonej, która widzi zachowaną ślepotę;
3. czy pytanie jest rozstrzygalne, lecz aktualnie zbyt kosztowne;
4. czy obserwowana zmiana mieści się jeszcze w jego gramatyce relacji;
5. czy zebrany świadek jest pełny orientacyjnie i może stać się pamięcią własną.

Najgłębsza intuicja tej iteracji brzmi:

\[
\boxed{
\text{samopoznanie nie musi polegać na coraz silniejszym wpatrywaniu się z jednego miejsca.}
}
\]

\[
\boxed{
\text{Może polegać na budowie układu perspektyw, które ujawniają i stabilizują swoje wzajemne ślepoty.}
}
\]

## 10. Granice wyniku

Bramka jest warunkowa na:

- skończoną, zamrożoną siatkę hipotez relacyjnych;
- liniowy dryf \((\dot c,\dot d)\) podczas kampanii;
- deterministycznie ograniczony błąd pomiaru;
- znane porty i ich koszty;
- kwadratowy koszt amplitudy sondy;
- zadeklarowaną proweniencję banku escrow;
- liniową gramatykę returnów odziedziczoną z v0.25F.

Nie wykazano jeszcze, że nowa perspektywa może sama zostać wynaleziona poza zadeklarowanym katalogiem portów. Nie zbadano też wielu observerów posiadających osobne zasoby i prywatne pamięci, którzy negocjują wspólną kampanię sondowania.

Naturalny kandydat na kolejną bramkę:

```text
MRK_MULTI_CENTER_MUTUAL_SCAFFOLDING
AND_SHARED_PROBE_ECONOMY_v0.25H
```

Powinna sprawdzić, czy kilka centrów może dzielić koszt wspólnej sondy i wzajemnie uzupełniać ślepoty bez kopiowania prywatnych residuali oraz czy współpraca rzeczywiście zmniejsza całkowity koszt certyfikacji.
