# MRK v0.8A — fundament rozszerzenia pomiarowego

## 1. Cel

MRK v0.7B wykazało w kontrolowanej domenie syntetycznej, że kandydackie piętro można certyfikować osiowo: każda przyjęta oś musi przeżyć iloraz przez pełną historię niższych pięter, nested cross-fitting, readback cykliczny, kontrolę losową, kontrolę ze zniszczoną topologią i leave-one-axis-out na holdoucie.

v0.8A zadaje pytanie silniejsze:

> Czy ten sam zamrożony konstruktor, bez podanej prawdziwej liczby pięter, skrystalizuje konieczny wymiar na rzeczywistym sygnale pomiarowym?

## 2. Stan mierzony i port

Dla chwili `t` stan widoczny modelu ma postać

\[
x_t=(y_{t-11:t},u_{t-11:t},u_{t+1:t+12})\in\mathbb R^{36},
\]

natomiast przewidywany odczyt wynosi

\[
Y_t=y_{t+1:t+12}\in\mathbb R^{12}.
\]

Przyszłe wyjście nie należy do stanu wejściowego. Znane przyszłe wejście jest traktowane jako jawny port środowiskowy.

Dwunastoelementowe

\[
z_t^{(0)}=y_{t-11:t}
\]

tworzy cykliczną kartę opóźnieniową. Cykliczność jest elementem modelu relacyjnego, nie twierdzeniem, że urządzenie fizyczne ma dosłowny pierścień dwunastu elementów.

## 3. Rekurencyjny lift

Zamrożony operator relacyjny v0.7B ma postać

\[
\mathcal R(z)_k=
\operatorname{center}
\tanh\!\left(
0.72z_kz_{k+1}
+0.25(z_{k+1}-z_{k-1})
+0.16\bigl(z_k^2-\langle z^2\rangle\bigr)
+0.08z_kz_{k+2}
\right).
\]

Kolejne kandydackie piętra:

\[
z_t^{(n+1)}=\mathcal R(z_t^{(n)}),
\qquad n=0,1,2.
\]

Operator jest wycentrowany i kowariantny względem cyklicznego przesunięcia indeksu.

## 4. Nowość względem historii

Nie każda funkcja piętra niżej jest nowym wymiarem. Dla kandydata `Z_n` i całej aktualnie widocznej historii `W_n` obliczany jest residual projekcyjny

\[
\widetilde Z_n=Z_n-P_{W_n}Z_n.
\]

W implementacji projekcja ma małą regularyzację ridge, dlatego ortogonalność jest numeryczna, a nie symbolicznie dokładna. W certyfikacie pomiarowym znormalizowana korelacja residualu z dawnym spanem wyniosła około

\[
3.62\cdot10^{-10}.
\]

## 5. Kandydackie osie

Najpierw dopasowywany jest model bieżącego stanu:

\[
\widehat Y^{(0)}=B_nx.
\]

Residual odczytu:

\[
E_n=Y-\widehat Y^{(0)}.
\]

Kandydackie kierunki otrzymujemy z rozkładu

\[
\frac1N\widetilde Z_n^\top E_n
=U\Sigma V^\top.
\]

Kolumny `U` są uporządkowanymi osiami wejściowymi nowego piętra. Krotność nie jest znana z góry.

## 6. Certyfikat rozwojowy osi

Oś `q_j` nie może wejść do globalnego piętra wyłącznie dlatego, że zmniejsza błąd na wspólnym dopasowaniu. Wymagane są:

\[
\min_e\Gamma_j(e)\ge\lambda_{\mathrm{MDL}},
\]

\[
p_j\ge p_{\min},
\qquad
\chi_j\ge\chi_{\min},
\qquad
\rho_j\ge\rho_{\min},
\]

oraz

\[
\operatorname{med}_e\Gamma_j(e)
\ge Q_{0.95}(\Gamma_j^{\mathrm{random}})+m_{\mathrm{random}}.
\]

W v0.8A:

\[
\lambda_{\mathrm{MDL}}=0.025,
\quad
p_{\min}=0.72,
\quad
\chi_{\min}=0.82,
\quad
\rho_{\min}=0.88.
\]

Oś kontekstowa może zostać zachowana w lokalnym atlasie, ale nie zwiększa globalnej rangi.

## 7. Certyfikat holdoutu

Dla zamrożonej osi wymagany jest indywidualny witness:

\[
\Gamma_j^{\mathrm{hold}}
=
\frac{L(M_{-j})-L(M)}{L(M_{-j})}
\ge 0.025,
\]

oraz przewaga nad 95. percentylem dopasowanych kierunków losowych.

Całe piętro musi dodatkowo przewyższyć wersję z takim samym przybliżonym budżetem, ale ze zniszczonym porządkiem sąsiedztwa:

\[
\Gamma^{\mathrm{floor}}
\ge
\Gamma^{\mathrm{topology-destroyed}}+0.015.
\]

## 8. Długi samoodczyt

Dodatni wynik okienkowy nie wystarcza. Kandydat powinien zachować korzyść w ciągłym free-runie, w którym późniejsze prawdziwe `y` nie resetuje stanu. To rozdziela lokalną korelację od trwałego prawa transportu.

## 9. Wynik logiczny

v0.8A dopuszcza cztery wyniki:

- `PASS_GLOBAL_MEASURED_FLOOR`;
- `PARTIAL_PASS_CONTEXTUAL_MEASURED_FLOOR`;
- `PASS_CONSERVATIVE_NO_BIRTH`;
- `FAIL`.

Brak narodzin jest wynikiem dodatnim metodologicznie tylko wtedy, gdy:

1. rank-1 i rank-2 są odzyskiwane w dodatnich kontrolach na zmierzonym nośniku;
2. kontrola zerowa nie tworzy piętra;
3. niejednoznaczna baza osi powoduje abstencję osiową, a nie fałszywą pewność;
4. żaden odrzucony kandydat nie zostaje ponownie wybrany po obejrzeniu holdoutu.

## 10. Werdykt

Warunki konserwatywnego wyniku zostały spełnione. W niezmodyfikowanych danych nie przyjęto żadnej osi:

\[
\boxed{r_{\mathrm{Silverbox}}=0,\qquad r_{\mathrm{Tanks}}=0.}
\]

Werdykt:

```text
PASS_CONSERVATIVE_NO_BIRTH
```

Nie jest to twierdzenie o braku relacyjnych pięter w przyrodzie. Jest to twierdzenie o braku dostatecznego świadka w zamrożonej klasie reprezentacji, operatora i danych.
