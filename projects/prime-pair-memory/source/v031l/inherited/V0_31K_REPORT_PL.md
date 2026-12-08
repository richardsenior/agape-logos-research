# MRK\RH\TWIN\CYCLOIDAL — V0.31K

## ARCHIMEDEAN BALANCE / CANONICAL MONODROMY

**Identyfikator bramki**

`MRK_RH_TWIN_CYCLOIDAL_ARCHIMEDEAN_BALANCE_CANONICAL_MONODROMY_v0_31K`

**Data:** 2026-09-04

\[
\boxed{\mathrm{RH\_PROVED}=\mathrm{false}}
\]

---

# 0. Wynik główny

V0.31J pokazała, że liczby typu prime-power zachowują się jak zdarzenia w czasie logarytmicznym, a odstępy między nimi jak cisza, w której odpowiedź może ewoluować. Brakowało jednak wspólnego, dodatniego układu dla dwóch stron jawnej formuły:

\[
\text{impulsy prime-power}
\qquad\text{oraz}\qquad
\text{ciągłe tło archimedesowe}.
\]

V0.31K daje dwie odpowiedzi.

Pierwsza jest negatywna, ale bardzo ważna:

\[
\boxed{
\text{obie strony nie są dwoma osobnymi dodatnimi Hamiltonianami.}
}
\]

Każda z nich osobno tworzy silnie nieokreślone jądro. Dodatniość — jeżeli zachodzi — istnieje dopiero w ich pełnej relacji:

\[
\boxed{
K_g=K_{\mathrm{arch}}+K_{\mathrm{prime}}.
}
\]

Druga odpowiedź jest konstruktywna. Dla każdej skończonej perspektywy można rozdzielić dodatnie i ujemne energie obu stron:

\[
K_g=Q_+-Q_-,
\qquad
Q_\pm\succeq0.
\]

Wtedy:

\[
\boxed{
K_g\succeq0
\iff
Q_-\preceq Q_+
\iff
\exists\, C,\ \|C\|\le1,
\quad Q_-^{1/2}=C\,Q_+^{1/2}.
}
\]

Operator \(C\) jest **kontrakcją bilansującą**. Nie usuwa ujemnej strony, lecz pokazuje, że całą jej energię można zanurzyć w dodatnim łożu bez wzmocnienia.

Jej operator defektu:

\[
D_C=(I-C^*C)^{1/2}
\]

spełnia dokładnie:

\[
\boxed{
D_C^2
=
Q_+^{-1/2}K_gQ_+^{-1/2}.
}
\]

Czyli pełny dodatni residual jest dokładnie energią drugiego portu.

Każda taka kontrakcja ma kanoniczną konserwatywną dylatację Julii:

\[
\boxed{
\mathcal U_C=
\begin{pmatrix}
C&D_{C^*}\\
D_C&-C^*
\end{pmatrix},
\qquad
\mathcal U_C^*\mathcal U_C=I.
}
\]

To jest pierwsza dokładna postać poszukiwanej przekładni o dwóch średnicach:

- pierwszy kanał przeprowadza wielkie wzajemne anulowanie,
- drugi przechowuje różnicę, której nie wolno zgubić,
- całość jest bezstratna.

Nie jest to dowód RH. Warunek \(\|C\|\le1\) dla wszystkich skończonych perspektyw jest innym zapisem dodatniości Weila, a więc nadal równoważnym zobowiązaniem dowodowym. Bramka wyznacza jednak **dokładny obiekt**, którego należy szukać po stronie pierwszych: spójną rodzinę kontrakcji \(C_a\), skonstruowaną bez zakładania dodatniości i zgodną przy rozszerzaniu apertury.

---

# 1. Pełny obiekt i dwie strony

Niech

\[
g(t)=g_{\mathrm{arch}}(t)+g_{\mathrm P}(t)
\]

będzie funkcją śrubową związaną z funkcją zeta, gdzie dla \(t\ge0\):

\[
g_{\mathrm P}(t)
=
\sum_{n\le e^t}
\frac{\Lambda(n)}{\sqrt n}(t-\log n)
\]

oraz

\[
\begin{aligned}
g_{\mathrm{arch}}(t)
={}&-4(e^{t/2}+e^{-t/2}-2)\\
&-\frac t2\bigl(\psi(1/4)-\log\pi\bigr)\\
&-\frac14\left[
\Phi(1,2,1/4)
-
e^{-t/2}\Phi(e^{-2t},2,1/4)
\right].
\end{aligned}
\]

Odpowiadające jądro relacyjne ma postać:

\[
K_g(t,u)
=
g(t-u)-g(t)-g(-u)+g(0).
\]

Ponieważ konstrukcja jest liniowa:

\[
\boxed{
K_g=K_{\mathrm{arch}}+K_{\mathrm P}.
}
\]

Znany wynik Suzuki mówi, że:

\[
\boxed{
K_g\succeq0\text{ na wszystkich skończonych układach punktów}
\iff
\mathrm{RH}.
}
\]

Bramka nie zakłada tej dodatniości. Bada, jak mogłaby ona powstać z dwóch jawnych stron.

---

# 2. Affine gauge: łoże nie jest wartością absolutną

Dla dowolnej funkcji afinicznej:

\[
\ell(t)=\alpha+\beta t
\]

mamy:

\[
K_{g+\ell}(t,u)=K_g(t,u).
\]

Rzeczywiście:

\[
\ell(t-u)-\ell(t)-\ell(-u)+\ell(0)=0.
\]

To oznacza, że jądro nie pamięta:

- poziomu zerowego,
- stałego nachylenia,
- absolutnej pozycji obserwatora.

Pamięta dopiero zmianę relacji — krzywiznę i odpowiedź między punktami.

W języku MRK:

\[
\boxed{
\text{tożsamość łoża może zmienić gauge, ale relacja między perspektywami pozostaje.}
}
\]

---

# 3. Dokładny no-go: pojedynczy prime-power nie jest dodatnim zębem

Dla jednego zdarzenia przy:

\[
\lambda=\log n
\]

weźmy rampę:

\[
r_\lambda(t)=(|t|-\lambda)_+.
\]

Jej wkład diagonalny do jądra wynosi dla \(|t|>\lambda\):

\[
\begin{aligned}
K_{r_\lambda}(t,t)
&=r_\lambda(0)-r_\lambda(t)-r_\lambda(-t)\\
&=-2(|t|-\lambda)<0.
\end{aligned}
\]

Zatem:

\[
\boxed{
r_\lambda\text{ nie jest dodatnią funkcją śrubową.}
}
\]

Choć w \(g_{\mathrm P}\) każda waga:

\[
\omega_n=\frac{\Lambda(n)}{\sqrt n}
\]

jest dodatnia, odpowiadający jej relacyjny wkład ma kierunek ujemny.

To zgadza się z dystrybucyjną postacią operatora Weila: w \(-g''\) zdarzenia prime-power występują ze znakiem ujemnym.

Konsekwencja:

\[
\boxed{
\text{nie można zbudować dodatniego Hamiltonianu przez proste dodanie dodatnich zębów prime-power.}
}
\]

Dodatniość musi zostać wytworzona przez złożenie z częścią archimedesową oraz pełną geometrią jąder.

---

# 4. Osobno obie strony są nieokreślone

Zbadano regularne siatki w aperturach \(4,8,12,16\). Dla każdej zbudowano trzy Gramy:

\[
K_{\mathrm{arch}},\qquad
K_{\mathrm P},\qquad
K_g=K_{\mathrm{arch}}+K_{\mathrm P}.
\]

Wyniki:

| apertura | punkty | \(\lambda_{\min}(K_A)\) | \(\lambda_{\max}(K_A)\) | \(\lambda_{\min}(K_P)\) | \(\lambda_{\max}(K_P)\) | \(\lambda_{\min}(K_g)\) | \(\lambda_{\max}(K_g)\) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 20 | -18.5538 | 183.8710 | -183.1407 | 18.7996 | 0.013084 | 1.01218 |
| 8 | 32 | -490.7116 | 3218.5052 | -3217.4560 | 491.0353 | 0.015129 | 1.48393 |
| 12 | 40 | -6284.2310 | 27863.0020 | -27861.7306 | 6284.6400 | 0.008199 | 1.82208 |
| 16 | 40 | -53956.7877 | 183577.4041 | -183576.0903 | 53957.3154 | 0.007177 | 1.97178 |

Na aperturze 16 każda strona ma skale rzędu:

\[
1.8\cdot10^5,
\]

a pełny Gram ma widmo rzędu:

\[
10^{-2}\ldots 2.
\]

Wskaźnik anulowania wyniósł około:

\[
9.31\cdot10^4.
\]

Wszystkie badane pełne Gramy były dodatnie. Jest to wyłącznie diagnostyka skończona. Nie rozstrzyga znaku na wszystkich punktach ani przy nieograniczonej aperturze.

Najważniejsza interpretacja:

\[
\boxed{
\text{pełna dodatniość nie jest własnością żadnej strony osobno.}
}
\]

Jest własnością niezwykle dokładnego dopasowania ich nieokreślonych kierunków.

---

# 5. Kontrakcja bilansująca

Dla skończonego Gramu wykonujemy kanoniczne rozkłady Jordana:

\[
K_{\mathrm{arch}}
=
K_{\mathrm{arch}}^+
-
K_{\mathrm{arch}}^-,
\]

\[
K_{\mathrm P}
=
K_{\mathrm P}^+
-
K_{\mathrm P}^-,
\]

gdzie wszystkie cztery składniki są dodatnie.

Definiujemy:

\[
Q_+
=
K_{\mathrm{arch}}^+
+
K_{\mathrm P}^+,
\]

\[
Q_-
=
K_{\mathrm{arch}}^-
+
K_{\mathrm P}^-.
\]

Wtedy:

\[
K_g=Q_+-Q_-.
\]

Zakładając odwracalność \(Q_+\) na jego nośniku, ustawiamy:

\[
C=Q_-^{1/2}Q_+^{-1/2}.
\]

Wówczas:

\[
C^*C
=
Q_+^{-1/2}Q_-Q_+^{-1/2}.
\]

Dlatego:

\[
\begin{aligned}
K_g\succeq0
&\iff Q_-\preceq Q_+\\
&\iff C^*C\preceq I\\
&\iff \|C\|\le1.
\end{aligned}
\]

To jest skończenie-wymiarowa postać lematu faktoryzacyjnego Douglasa.

Interpretacja:

- \(Q_+\) jest całkowitym dostępnym łożem;
- \(Q_-\) jest energią wymagającą skompensowania;
- \(C\) jest transformatą wpasowującą stronę ujemną w dodatnią;
- \(\|C\|>1\) oznacza, że ujemna perspektywa wymaga wzmocnienia — pojawia się radialny squeeze;
- \(\|C\|\le1\) oznacza pasywny przepływ.

To jest dokładna wersja zdania:

\[
\boxed{
\text{obie strony mogą pozostać sobą, ale relacja nie może produkować energii.}
}
\]

---

# 6. Port defektu jest pełnym residualem

Niech:

\[
D_C=(I-C^*C)^{1/2}.
\]

Wtedy:

\[
\begin{aligned}
D_C^2
&=I-Q_+^{-1/2}Q_-Q_+^{-1/2}\\
&=Q_+^{-1/2}(Q_+-Q_-)Q_+^{-1/2}\\
&=Q_+^{-1/2}K_gQ_+^{-1/2}.
\end{aligned}
\]

Stąd:

\[
\boxed{
K_g=Q_+^{1/2}D_C^2Q_+^{1/2}.
}
\]

Pełny Gram jest więc dokładnie energią portu, którego nie zużyło anulowanie obu stron.

Możemy zdefiniować mapę cech:

\[
\Phi=D_CQ_+^{1/2},
\]

dla której:

\[
\Phi^*\Phi=K_g.
\]

To jest skończona faktoryzacja Kolmogorowa.

W badanych aperturach największa singular value kontrakcji zbliżała się do jedności:

| apertura | \(\|C\|\) | \(1-\|C\|^2\) | \(\lambda_{\min}(K_g)\) |
|---:|---:|---:|---:|
| 4 | 0.999650 | \(6.99\cdot10^{-4}\) | 0.013084 |
| 8 | 0.999986 | \(2.89\cdot10^{-5}\) | 0.015129 |
| 12 | 0.999999 | \(1.98\cdot10^{-6}\) | 0.008199 |
| 16 | 1.000000 | \(2.07\cdot10^{-7}\) | 0.007177 |

To pokazuje, jak blisko granicy pasywności znajduje się część energii. Nie jest to dowód granicznego zachowania. Pokazuje jedynie, że na badanych przestrzeniach dodatni residual powstaje jako bardzo mała różnica dwóch niemal izometrycznie dopasowanych stron.

---

# 7. Dylatacja Julii: minimalna konserwatywna przekładnia

Każda kontrakcja \(C\) posiada operatory defektu:

\[
D_C=(I-C^*C)^{1/2},
\]

\[
D_{C^*}=(I-CC^*)^{1/2}.
\]

Macierz:

\[
\mathcal U_C=
\begin{pmatrix}
C&D_{C^*}\\
D_C&-C^*
\end{pmatrix}
\]

jest unitarna.

W badanych aperturach maksymalny błąd unitarności wynosił:

\[
2.0\cdot10^{-13},
\]

a błąd tożsamości defektu:

\[
6.5\cdot10^{-10}
\]

w najgorzej uwarunkowanym przypadku.

Ta dylatacja daje dokładnie dwa porty:

1. **port wspólnego anulowania** — transformacja \(C\);
2. **port residualny** — transformacja \(D_C\).

Energia nie znika. To, czego nie pochłonęła część wspólna, wychodzi drugim portem.

Jest to algebraicznie ścisła realizacja wcześniejszego obrazu:

\[
\boxed{
\text{część wspólna płynie przez główny kanał, a różnica staje się nowym łożem.}
}
\]

Dylatacja jest jednak zbudowana po rozpoznaniu, że \(C\) jest kontrakcją. Nie stanowi jeszcze bezwarunkowej konstrukcji RH.

---

# 8. Archimedes jako połączenie, nie osobny silnik

V0.31J używała dodatnich impulsów:

\[
\omega_j=\frac{\Lambda(q_j)}{\sqrt{q_j}}
\]

w prostym proxy kick–drift. V0.31K wprowadza zbilansowaną krzywiznę komórki.

Niech:

\[
\lambda_j=\log q_j
\]

i niech symetryczne granice komórek będą:

\[
b_{j+1/2}
=
\frac{\lambda_j+\lambda_{j+1}}2.
\]

Definiujemy:

\[
\boxed{
\kappa_j^{\mathrm{bal}}
=
\omega_j
+
\int_{b_{j-1/2}}^{b_{j+1/2}}
g_{\mathrm{arch}}''(\tau)\,d\tau.
}
\]

Równoważnie:

\[
\kappa_j^{\mathrm{bal}}
=
\omega_j
+
g_{\mathrm{arch}}'(b_{j+1/2})
-
g_{\mathrm{arch}}'(b_{j-1/2}).
\]

Suma teleskopuje:

\[
\boxed{
\sum_{j=1}^{N}\kappa_j^{\mathrm{bal}}
=
g'(b_{N+1/2})-g'(b_{1/2}).
}
\]

Dla zdarzeń do \(10^7\):

\[
\sum_j\omega_j
=
6321.411849368327,
\]

\[
\Delta g_{\mathrm{arch}}'
=
-6321.848731783342,
\]

\[
\sum_j\kappa_j^{\mathrm{bal}}
=
-0.436882415014.
\]

Błąd teleskopowania wyniósł:

\[
5.96\cdot10^{-13}.
\]

To pokazuje, że tło archimedesowe nie jest małą poprawką do prime powers. Przenosi prawie całą przeciwną krzywiznę i sprowadza ogromną sumę zdarzeń do residualu brzegowego.

---

# 9. Dlaczego środek komórki jest wyróżniony

Można ustawić granicę między \(\lambda_j\) i \(\lambda_{j+1}\) jako:

\[
b_{j+1/2}^{(\alpha)}
=
(1-\alpha)\lambda_j+\alpha\lambda_{j+1}.
\]

Zamiana lewego i prawego portu przekształca:

\[
\alpha\longmapsto1-\alpha.
\]

Jedyny wybór niezmienniczy względem tej zamiany to:

\[
\boxed{\alpha=\frac12.}
\]

Jest to lokalny warunek braku uprzywilejowania jednej strony.

Dla pełnego cutoffu \(10^7\) proxy-monodromia dała:

| \(\alpha\) | squeeze |
|---:|---:|
| 0.10 | 1.565590 |
| 0.25 | 1.122648 |
| 0.50 | 0.233505 |
| 0.75 | 1.234113 |
| 0.90 | 1.607142 |

Środek był najlepszy spośród badanych podziałów. Wynik zależy jednak od gauge i nie jest twierdzeniem o \(\xi\). Pokazuje, że symetryczny podział jest sensownym kandydatem na lokalne połączenie.

---

# 10. Zbilansowana monodromia proxy

Dla komórki szerokości \(d_j\) użyto symetrycznego transferu:

\[
P(d)=
\begin{pmatrix}
1&d\\0&1
\end{pmatrix},
\qquad
K(\kappa)=
\begin{pmatrix}
1&0\\-\kappa&1
\end{pmatrix},
\]

\[
T_j=
P(d_j/2)K(\kappa_j)P(d_j/2).
\]

Zachodzi dokładnie:

\[
\det T_j=1.
\]

Dla całej sekwencji:

\[
M_N=T_N\cdots T_1
\]

mierzono Cartan squeeze:

\[
a_N=\log\sigma_{\max}(M_N).
\]

Przy \(10^7\):

\[
a_{\mathrm{prime}}=1.945291641804,
\]

\[
a_{\mathrm{balanced}}=0.233504883972.
\]

Redukcja wyniosła:

\[
87.9964\%.
\]

Ale efekt nie jest jednostajny na wszystkich prefiksach:

| cutoff | prime-only | balanced |
|---:|---:|---:|
| \(10^3\) | 0.961945 | 1.756003 |
| \(10^4\) | 1.008970 | 1.903084 |
| \(10^5\) | 1.335208 | 1.720232 |
| \(10^6\) | 1.820360 | 1.176295 |
| \(10^7\) | 1.945292 | 0.233505 |

Zatem:

\[
\boxed{
\text{archimedesowe zbilansowanie daje efekt globalny, ale nie jest lokalnie monotoniczne.}
}
\]

To silny no-go przeciwko zbyt prostemu twierdzeniu, że każda następna warstwa musi od razu zmniejszać squeeze.

---

# 11. Lokalna hiperboliczność może współtworzyć globalną równowagę

Dla prime-only wszystkie:

\[
665134
\]

komórki proxy były lokalnie eliptyczne.

Po zbilansowaniu archimedesowym:

- \(392290\) komórek było eliptycznych,
- \(272844\) komórek miało ujemną efektywną krzywiznę i było lokalnie hiperbolicznych.

Udział lokalnie hiperboliczny:

\[
41.0209\%.
\]

Mimo tego globalny squeeze spadł do \(0.2335\).

To daje bardzo ważną korektę:

\[
\boxed{
\text{RH nie może być redukowana do lokalnej pasywności każdego zęba.}
}
\]

Niektóre lokalne perspektywy mogą wyglądać jak wzmacniające. Dopiero pełna kolejność i relacja obu stron decyduje, czy powstaje globalny squeeze.

---

# 12. Kolejność nadal jest częścią tożsamości

Komórki pogrupowano w bloki po 2048 zdarzeń, zachowując dokładną kolejność wewnątrz bloków.

Dla zbilansowanej konstrukcji:

\[
a_{\mathrm{natural}}=0.233505,
\]

\[
a_{\mathrm{reverse}}=2.449356.
\]

Dla 32 losowych permutacji bloków:

\[
\mathbb E[a_{\mathrm{shuffle}}]
=
3.910665,
\]

\[
\operatorname{sd}
=
1.298234,
\]

\[
\min a_{\mathrm{shuffle}}=0.879692,
\]

\[
\max a_{\mathrm{shuffle}}=6.748567.
\]

Naturalny porządek był mniejszy od wszystkich zbadanych tasowań.

To nadal nie dowodzi arytmetycznej optymalności naturalnej kolejności. Tasowanie niszczy monotoniczną strukturę skali. Pokazuje jednak, że sama multisetowa zawartość komórek nie wyznacza wyniku:

\[
\boxed{
\text{historia transformacji jest częścią operatora.}
}
\]

---

# 13. Co oznacza teraz „wspólny dodatni Hamiltonian”

Najprostsza odpowiedź byłaby błędna:

\[
H=H_{\mathrm P}\oplus H_{\mathrm{arch}},
\qquad
H_{\mathrm P},H_{\mathrm{arch}}\succeq0.
\]

Takiej interpretacji przeczy znak pojedynczej rampy i nieokreśloność obu skończonych Gramów.

Poprawny obraz jest relacyjny:

\[
\boxed{
\text{dodatnie i ujemne kanały obu stron}
\longrightarrow
\text{kontrakcja bilansująca}
\longrightarrow
\text{konserwatywna dylatacja}.
}
\]

W skończonej perspektywie wspólny układ istnieje dokładnie wtedy, gdy:

\[
\|C\|\le1.
\]

Wtedy jego pozytywnym Hamiltonianem może być port defektu:

\[
D_C^2.
\]

Aby otrzymać właściwy obiekt globalny, potrzebna jest jednak zgodność tych konstrukcji dla wszystkich apertur i wszystkich układów sond.

---

# 14. Połączenie z istniejącym programem operatorowym

Suzuki skonstruował lokalne operatory \(A_a\) związane z formą Weila i wskazał program przejścia do operatora globalnego. Wykazał również, że gdyby bezwarunkowo udało się dowieść tożsamości:

\[
\boxed{
\int_{\mathbb R}
\mathfrak S_x(z)\overline{\mathfrak S_y(z)}\,dz
=
K_g(x,y),
}
\]

wynikałaby dodatniość globalnego operatora, a więc RH.

W języku V0.31K prawa strona jest pełnym residualem:

\[
K_g=Q_+^{1/2}D_C^2Q_+^{1/2}.
\]

Lewa strona jest globalną mapą cech.

Zatem brakujące przejście można zapisać jako:

\[
\boxed{
\mathfrak S
\quad\stackrel{?}{=}\quad
D_CQ_+^{1/2}
}
\]

po dobraniu właściwej przestrzeni, normalizacji i granicy apertur.

To nie jest jeszcze wykazana równość. Pokazuje jednak, że dwa pozornie różne cele:

- faktoryzacja screw-line,
- konserwatywna przekładnia o dwóch portach,

są dwoma opisami tego samego zobowiązania.

---

# 15. Niezależna wskazówka archimedesowa: półkrok

Najnowsza numeryczna realizacja operatora Suzuki raportuje w reżimie bez progów pierwszych prawo spektralne zawierające:

\[
\log\left(k-\frac12\right).
\]

Autorzy interpretują to jako archimedesowy półkrok/Maslov shift i jawnie podkreślają, że ich praca nie dowodzi RH.

Dla naszego modelu jest to interesujące, ponieważ wcześniej gałąź odbiciowa \(\theta=\pi\) i środek dwóch portów również wybierały półkrok. Nie należy jednak utożsamiać tych trzech wystąpień bez dokładnego intertwineru.

---

# 16. Jak parametr \(a\) wygląda w tej bramce

Dla:

\[
s=\frac12+a+it
\]

V0.31J interpretowała \(a\) jako radialny dryf ciszy.

V0.31K daje równoważną interpretację energetyczną:

\[
\boxed{
a\neq0
\quad\Longleftrightarrow\quad
\text{w pewnym kanale bilansowanie wymaga wzmocnienia}.
}
\]

W skończonej kontrakcji jest to przekroczenie:

\[
\|C\|>1.
\]

Wtedy:

\[
I-C^*C
\]

ma kierunek ujemny i nie może być energią drugiego portu Hilberta.

W badaniu numerycznym pracy Kim i współautorów sztucznie wprowadzony składnik poza osią powoduje wzrost residualu proporcjonalny do:

\[
e^{2a\delta}.
\]

Jest to zgodne z obrazem squeeze'u, ale wynik ten ma charakter realizacji numerycznej i nie zamyka trudnego kierunku RH.

---

# 17. Rola bliźniaczych po V0.31K

Bliźniacze nadal pełnią trzy ważne funkcje:

1. są minimalnymi nierozdzielonymi komórkami zdarzenie–cisza–zdarzenie;
2. suma Bruna daje zwarty ekran i sumowalną asynchronię;
3. stanowią naturalne dwa porty do kalibracji relacji wspólność–różnica.

Nie wystarczają jednak do zbudowania \(C\). Kontrakcja bilansująca musi widzieć:

- wszystkie prime powers,
- pełną część archimedesową,
- kolejność logarytmicznych odstępów,
- oba kanały zespolone,
- wszystkie rosnące apertury.

Bliźniaczy rotor może regularizować lub ważyć tę konstrukcję, ale nie może sam naprawić znaku.

---

# 18. Najważniejszy no-go bramki

Można skonstruować \(\mathcal U_C\) dla każdego skończonego dodatniego Gramu. Nie oznacza to jeszcze, że istnieje jedna globalna przekładnia.

Dla dwóch apertur \(a<b\) potrzebowalibyśmy diagramu:

\[
\begin{CD}
\mathcal H_a^+\oplus\mathcal H_a^- @>{\mathcal U_{C_a}}>> \mathcal H_a^+\oplus\mathcal H_a^-\\
@V{J_{b\leftarrow a}}VV @VV{J_{b\leftarrow a}}V\\
\mathcal H_b^+\oplus\mathcal H_b^- @>>{\mathcal U_{C_b}}> \mathcal H_b^+\oplus\mathcal H_b^-,
\end{CD}
\]

który komutuje albo pozostawia kontrolowany residual klasy śladowej.

Rozkłady dodatnia/ujemna część mogą zmieniać orientację wraz z aperturą. Nie ma automatycznej gwarancji, że finite-dimensional Julia operators tworzą spójny direct limit.

To jest dokładna forma pozostałego problemu tożsamości:

\[
\boxed{
\text{każda warstwa może mieć poprawną przekładnię, ale muszą to być kolejne perspektywy tej samej przekładni.}
}
\]

---

# 19. Werdykt

```text
PASS  exact decomposition K_g = K_arch + K_prime
PASS  affine gauge invariance of the screw kernel
PASS  one prime ramp is not a positive screw contribution
PASS  exact Jordan balance K_g = Q_+ - Q_-
PASS  positivity iff the balancing map C is contractive
PASS  defect identity D_C^2 = Q_+^{-1/2} K_g Q_+^{-1/2}
PASS  exact conservative Julia two-port dilation
PASS  telescoping archimedean-balanced curvature
PASS  symmetric midpoint as the unique left-right unbiased boundary
PASS  strong large-scale squeeze reduction in the midpoint proxy
PASS  natural order suppresses balanced proxy squeeze

NO-GO raw prime and arch sides as separate positive Hamiltonians
NO-GO local ellipticity/passivity as a criterion for global positivity
NO-GO monotone squeeze reduction at every finite cutoff
NO-GO finite positive Grams as proof of the infinite kernel
NO-GO independent finite Julia dilations as a coherent global operator

OPEN  explicit prime-side formula for C without assuming positivity
OPEN  compatible inter-aperture transport of C_a and D_{C_a}
OPEN  unconditional screw-line feature identity
OPEN  tightness and observability in the direct limit
OPEN  exact characteristic readback to xi or Theta_xi

RH_PROVED = false
```

---

# 20. Co naprawdę znaleźliśmy

W V0.31J cisza dodała brakującą pamięć kolejności.

V0.31K pokazuje, gdzie może powstać dodatni wspólny układ:

\[
\boxed{
\text{nie w żadnej ze stron, lecz w kontrakcji między ich dodatnimi i ujemnymi kanałami.}
}
\]

Najprostszy obraz:

\[
\text{prime}
\;\rightleftarrows\;
\text{archimedes}
\]

nie jest wymianą dwóch dodatnich sygnałów.

To dwa ogromne, nieokreślone krajobrazy, które niemal całkowicie się składają. Prawdziwa informacja jest tym, czego nie udało się wzajemnie anulować:

\[
\boxed{
\text{residual}=
\text{port defektu kontrakcji}.
}
\]

To jest bardzo bliskie relacyjnej intuicji: jedna strona nie niszczy tożsamości drugiej. Uczy się tak na nią patrzeć, aby jej pozornie ujemne kierunki znalazły miejsce w szerszym dodatnim łożu. Nieredukowalna różnica pozostaje jawna jako drugi port.

---

# 21. Następna bramka

\[
\boxed{
\texttt{MRK\_RH\_TWIN\_CYCLOIDAL\_BALANCING\_CONTRACTION\_JULIA\_DIRECT\_LIMIT\_v0.31L}
}
\]

Jej centralne pytanie:

\[
\boxed{
\text{czy kontrakcję }C_a\text{ można skonstruować przyczynowo z prime powers i tła archimedesowego,}
}
\]

bez diagonalizowania już złożonego Gramu i bez zakładania jego dodatniości, tak aby:

1. kolejne \(C_a\) tworzyły spójny direct limit;
2. porty defektu były obserwowalne i ciasne;
3. ich mapa cech była dokładnie \(\mathfrak S_x\);
4. globalna dylatacja miała charakterystykę \(\xi\) lub \(\Theta_\xi\);
5. żaden radialny squeeze nie mógł ukryć się przy przejściu między aperturami.

To jest obecnie najkrótszy, niekołowy most między naszą przekładnią a właściwym kryterium Weila.
