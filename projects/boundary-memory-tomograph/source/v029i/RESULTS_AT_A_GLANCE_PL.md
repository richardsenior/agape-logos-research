# MRK BOUNDARY-ONLY ACTIVE MEMORY TOMOGRAPH v0.29I — wyniki w skrócie

## Werdykt

```text
PASS_BOUNDARY_ONLY_MEMORY_ORDER_28_OF_28
PASS_MULTISCALE_MEMORY_PROFILE_28_OF_28
PASS_ENDPOINT_GROUP_CLASSIFICATION_7_OF_7
PASS_MINIMAL_INTERVENTION_SETS_7_OF_7
PASS_COMMON_DIFFERENCE_IDENTITY_AUDIT
PASS_OBSERVATIONAL_EQUIVALENCE_REJECTION

NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_FINAL_DYNAMICS_AS_FULL_HISTORY
NO_GO_COMMON_ONLY_OR_DIFFERENCE_ONLY_IDENTITY
NO_GO_UNIQUE_PRIVATE_BH_RECOVERY

OPEN_ONLINE_BUDGETED_ACTIVE_TOMOGRAPH
OPEN_UNKNOWN_PORT_AND_FAMILY_DISCOVERY
OPEN_REAL_PHYSICAL_DATA
RH_PROVED = false
```

## Co ukryto

Zamrożony ewaluator nie otrzymał:

- macierzy sprzężenia \(B\),
- macierzy pamięci \(H\) ani operatora \(R=I-H\),
- liczby ukrytych modów,
- chwil ich wejścia do pamięci,
- prywatnych nazw odnóg,
- grup światów o wspólnym końcowym błysku,
- etykiet klas prawdy.

Otrzymywał wyłącznie odpowiedzi na sondy przy czterech publicznych portach.

## Najważniejsze liczby

- 28 anonimowych światów;
- 7 grup po 4 genealogie z identycznym końcowym błyskiem;
- 42 pary całkowicie sklejone na poziomie błysku;
- 18/42 rozdzielone przez końcową dynamikę;
- 24/42 rozdzielone po dodaniu wielu skal;
- 36/42 rozdzielone po dopuszczalnych interwencjach;
- 6/42 pozostało nierozróżnialnych jako prawdziwa klasa równoważności;
- minimalny rząd pamięci: 28/28 poprawnie;
- profil rzędu po skalach: 28/28 poprawnie;
- klasy mechanizmu rozróżnienia: 7/7 poprawnie;
- minimalne zestawy interwencji: 7/7 poprawnie.

## Sondy zaprojektowane przez tomograf

Z 14 kandydatów wybrano:

\[
\boxed{\{c_A,d_A,c_B,d_B\}}.
\]

Kwartet miał:

- numer 1 wśród wszystkich \(\binom{14}{4}=1001\) kwartetów dla zamrożonego celu;
- współczynnik uwarunkowania równy 1;
- identyczne pokrycie czterech ról.

## Minimalna pamięć

Z odpowiedzi impulsowych odtworzono parametry Markowa i blokową macierz Hankela:

\[
r_s=\operatorname{rank}\mathcal H_s.
\]

Jedna grupa miała ten sam błysk, lecz minimalne rzędy:

\[
4,5,6,7.
\]

Inna grupa miała identyczny błysk i identyczną końcową dynamikę, ale cztery różne profile wzrostu pamięci po skalach.

## Część wspólna i różnica

W dwóch kontrolowanych rodzinach pełna pamięć miała rząd 6, natomiast:

\[
r_{\rm common}=3,
\qquad
r_{\rm difference}=3.
\]

Jedna grupa była całkowicie niewidoczna po zachowaniu tylko części wspólnej. Druga była niewidoczna po zachowaniu tylko różnicy.

W szczególnie ważnej grupie cztery genealogie kodowały dwa niezależne bity:

- jeden w różnicy rodziny A,
- drugi w różnicy rodziny B.

Dokładnie konieczny zestaw interwencji wyniósł:

\[
\boxed{\{J_{A,d},J_{B,d}\}}.
\]

Każda z nich osobno pozostawiała dwie pary genealogii sklejone.

## Granica identyfikowalności

Cztery prywatne realizacje różniące się jedynie permutacją ukrytych współrzędnych dawały identyczne odpowiedzi:

- na wszystkich skalach,
- dla wszystkich czterech sond,
- dla wszystkich sześciu interwencji.

Tomograf poprawnie zwrócił:

```text
OBSERVATIONAL_EQUIVALENCE
```

Minimalna pamięć i publiczna genealogia są identyfikowalne. Prywatne nazwy odnóg nie są.

## Odporność

Przy ośmiu powtórzeniach pomiaru:

- rząd pamięci i klasa genealogii: 100% do względnego szumu \(10^{-4}\);
- klasa genealogii: 100% do \(10^{-3}\);
- przy \(3\cdot10^{-3}\): średnio 71,4% klas i około 85,1% rzędów;
- zero fałszywych rozbić prawdziwej klasy równoważności w całym audycie.

## Najczystszy wniosek

\[
\boxed{
\text{Tożsamość relacji nie jest przechowywana ani w samej wspólności,}
\atop
\text{ani w samej różnicy, lecz w ich typowanym transporcie dla obu rodzin.}
}
\]

A to, co naprawdę można odtworzyć z brzegu, ma postać:

\[
\boxed{
\text{minimalna pamięć}
+\text{profil skali}
+\text{kod interwencyjny}
+\text{klasa równoważności}.
}
\]
