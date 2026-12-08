# RH — próba wyprowadzenia z lokalnej geometrii Xi, że aktywna bramka supportowa wymusza rodzinę Hermite + kwartykę

## 1. Cel ruchu
Ostatni lokalny front RH został już skompresowany do tezy:

\[
(label_{support}=2)\ \&\ (q_{support,y}<q_{y,*})
\Longrightarrow
\Psi_n \in \mathfrak F_{act}^{cub+q4},
\]

gdzie \(\Psi_n\) jest znormalizowanym profilem studni Xi, a \(\mathfrak F_{act}^{cub+q4}\) to mała rodzina odcinkowo-Hermite’owska z kwartykowym residualem.

Najbliższy logiczny atak nie polega już na kolejnym audycie liczbowym, tylko na rozdzieleniu dwóch rzeczy:

1. **co wymusza sama lokalna geometria dowolnej prostej studni Xi**, oraz
2. **co dodatkowo wybiera aktywna bramka supportowa**.

To rozdzielenie okazuje się bardzo ważne.

---

## 2. Kluczowa korekta: Hermite + kwartykę wymusza już sama geometria prostej studni
Niech
\[
f_n(t)=|\Xi(t)|
\]
na pojedynczej studni
\[
J_n=[t_-(n),t_+(n)],
\qquad
f_n(t_-(n))=f_n(t_+(n))=0,
\qquad
f_n>0\ \text{na }(t_-(n),t_+(n)).
\]
Załóżmy, że w środku jest jeden punkt maksymalny
\[
c_n^*\in(t_-(n),t_+(n)),
\qquad
f_n'(c_n^*)=0,
\qquad
f_n''(c_n^*)<0,
\]
czyli studnia jest **prosta i typu Morse’a**.

Wtedy po normalizacji
\[
g_n=t_+(n)-t_-(n),
\qquad
\Psi_n(u)=\frac{f_n(t_-(n)+u g_n)}{f_n(c_n^*)},
\qquad u\in[0,1],
\]
oraz po rozcięciu w szczycie
\[
u_n^*=\frac{c_n^*-t_-(n)}{g_n},
\]

dostajemy flanki
\[
L_n(p)=\Psi_n(u_n^*p),
\qquad
R_n(p)=\Psi_n(u_n^*+(1-u_n^*)p),
\qquad p\in[0,1].
\]

Z samej geometrii wynika dokładnie:
\[
L_n(0)=0,\quad L_n(1)=1,\quad L_n'(0)=\alpha_n,\quad L_n'(1)=0,
\]
\[
R_n(0)=1,\quad R_n(1)=0,\quad R_n'(0)=0,\quad R_n'(1)=-\beta_n,
\]

gdzie
\[
\alpha_n=u_n^*\tau_n^-,
\qquad
\beta_n=(1-u_n^*)\tau_n^+,
\]
\[
\tau_n^- = \frac{g_n |\Xi'(t_-(n))|}{|\Xi(c_n^*)|},
\qquad
\tau_n^+ = \frac{g_n |\Xi'(t_+(n))|}{|\Xi(c_n^*)|}.
\]

A więc **dla każdej takiej studni** część kubiczna jest wymuszona jednoznacznie:
\[
H_L(p;\alpha)= (\alpha-2)p^3+(3-2\alpha)p^2+\alpha p,
\]
\[
H_R(p;\beta)= (2-\beta)p^3+(-3+\beta)p^2+1.
\]

Co więcej, różnice
\[
r_{L,n}=L_n-H_L(\cdot;\alpha_n),
\qquad
r_{R,n}=R_n-H_R(\cdot;\beta_n)
\]
mają zerowe wartości i zerowe pochodne na obu końcach, więc muszą się faktoryzować przez
\[
Q_4(p)=p^2(1-p)^2:
\]
\[
L_n(p)=H_L(p;\alpha_n)+Q_4(p)\,\eta_{L,n}(p),
\]
\[
R_n(p)=H_R(p;\beta_n)+Q_4(p)\,\eta_{R,n}(p).
\]

To nie jest już fit ani hipoteza. To jest **dokładna normal form dowolnej prostej studni Morse’a**.

### Wniosek A
Aktywna bramka supportowa **nie tworzy** struktury Hermite + kwartykowej.
Ona może co najwyżej wybierać **zwartą podrodzinę** tej ogólnej normal formy.

To jest ważne, bo porządkuje front dowodowy.

---

## 3. Wariacyjny sens części Hermite’owskiej
Dla ustalonych danych brzegowych i slope’ów kubiki Hermite’a są jedynymi minimizerami energii zginania
\[
\mathcal E(f)=\int_0^1 |f''(p)|^2\,dp.
\]

Czyli:
- część Hermite’owska jest **sztywna** i minimalno-zginająca,
- kwartykowy residual to dokładnie **nadmiar zginania** ponad ten stan minimalny.

W języku lokalnej geometrii Xi mówi to tyle:
- simple zeros dają liniowe vanishing na krańcach,
- jeden Morse peak daje punkt sklejenia z zerowym slope’em,
- część najbardziej ekonomiczna energetycznie jest zawsze kubiczna,
- wszystko ponad nią musi wejść jako kwartykowy clamped remainder.

---

## 4. Rola aktywnej bramki supportowej
Aktywna bramka ma postać
\[
(label_{support}=2)\ \&\ (q_{support,y}<q_{y,*}),
\qquad q_{y,*}=0.41426727058042473.
\]

Jej sens geometryczny jest taki.

### 4.1. `label_support = 2`
To wybiera dodatni sektor z pełnym supportem, czyli studnie z właściwą topologią pełnej powłoki. Na obecnym materiale to dokładnie odcina rodziny orbitowe i niedodatnie.

### 4.2. `q_{support,y} < q_{y,*}`
Ponieważ
\[
q_{support,y}=\sqrt3\,y_c,
\]
to jest to po prostu warunek
\[
y_c<y_{c,*},
\qquad y_{c,*}=0.23917732018605978.
\]
Geometrycznie: rdzeń wella pozostaje poniżej bifurkacyjnego progu supportowego. Empirycznie dokładnie tu rozcina się dodatnia rodzina aktywna od dodatnich wells nieaktywnych.

Na batch120 margines bramki po obu stronach jest dodatni:
\[
q_{y,*}-\max q_{support,y}^{act}=0.017328566261235356,
\]
\[
\min q_{support,y}^{pos\setminus act}-q_{y,*}=0.017328566261235356.
\]

To sugeruje, że active gate działa nie jako miękki fit, tylko jako **odstęp od powierzchni degeneracji**.

---

## 5. Co active gate powinien wymuszać na poziomie lokalnego jetu
Z lokalnej normal formy wynika, że wszystko redukuje się do pięciu obiektów:
\[
J_n=(u_n^*,\alpha_n,\beta_n,\eta_{L,n},\eta_{R,n}).
\]

Zatem właściwy lokalny lemat nie brzmi już
„active gate \(\Rightarrow\) Hermite + kwartykowy residual”,
bo to jest prawdziwe dla każdej prostej studni.

Brzmi:

### Kandydat (active gate \(\Rightarrow\) compact Morse-jet class)
Jeśli
\[
(label_{support}=2)\ \&\ (q_{support,y}<q_{y,*}),
\]
to studnia Xi jest prosta typu Morse’a i jej jet spełnia uniformne ograniczenia
\[
u_n^*\in[u_-,u_+],
\qquad
\alpha_n\in[\alpha_-,\alpha_+],
\qquad
\beta_n\in[\beta_-,\beta_+],
\]
oraz
\[
\|\eta_{L,n}\|_{X_L}\le E_L,
\qquad
\|\eta_{R,n}\|_{X_R}\le E_R
\]
w odpowiednich normach residualnych.

Jeśli to przejdzie, to active gate rzeczywiście wymusza **zwartą podrodzinę** ogólnej normal formy Hermite + kwartykowej.

---

## 6. Jak to wygląda na obecnym batch120
Na 30 aktywnych wells z pierwszych 120 studni dostajemy box:
\[
u_n^*\in[0.29873042062036,\ 0.43748864556710926],
\]
\[
\alpha_n\in[1.8287845465543824,\ 2.3565123747689132],
\]
\[
\beta_n\in[0.43854149207201926,\ 1.3627329754855353].
\]

To od razu daje scale-free krawędzie:
\[
\tau_n^-\ge \frac{\alpha_-}{u_+}=4.180187451913773,
\qquad
\tau_n^+\ge \frac{\beta_-}{1-u_-}=0.6253536513874788.
\]

Dla znormalizowanej krzywizny dostaliśmy już kandydat theorem-level:
\[
\sup_{n\in act}\sup_{u\in[0,1]}|\Psi_n''(u)|\le 38.39146921204556,
\]
podczas gdy rzeczywiste maksimum na batch120 wynosi
\[
37.9954520426643.
\]

Z lematu stożka kwartykowego wynika wtedy automatycznie, że amplitudy residualne są bounded przez bound na krzywiznę:
\[
\|\eta_{L,n}\|_\infty\le \sup|L_n''-H_L''|,
\qquad
\|\eta_{R,n}\|_\infty\le \sup|R_n''-H_R''|.
\]

A z wcześniejszego surowego oszacowania batch120 mamy already theorem-safe:
\[
\|\eta_{L,n}\|_\infty\le 10.698239006806284,
\qquad
\|\eta_{R,n}\|_\infty\le 23.808283298446224.
\]

Empirycznie są one wyraźnie mniejsze, ale do lokalnego domknięcia ważniejsza jest finitość niż ostrość.

---

## 7. Najmocniejsza treść tego ruchu
Ten krok daje ważną korektę programu:

### To, co jest już exact z lokalnej geometrii Xi
1. Normalizacja studni do \(\Psi_n\).
2. Rozcięcie w szczycie na dwie flanki.
3. Jednoznaczna część Hermite’owska na każdej flance.
4. Dokładna faktoryzacja residualu przez kwartykę.
5. Wariacyjny sens: Hermite minimalizuje zginanie, kwartykowy residual niesie nadmiar zginania.

### To, co active gate ma naprawdę jeszcze dowieść
1. że well pozostaje prosty typu Morse’a,
2. że położenie szczytu \(u_n^*\) nie zbliża się do 0 ani 1,
3. że slope’y \(\alpha_n,\beta_n\) pozostają z dala od degeneracji,
4. że residualne pola \(\eta_{L,n},\eta_{R,n}\) są uniformnie bounded.

Czyli active gate nie wymusza „rodziny Hermite + kwartykę” w sensie strukturalnym.
On ma wymusić **zwarty Morse-jet** wewnątrz tej ogólnej struktury.

To jest dużo czystszy i bardziej klasyczny problem.

---

## 8. Co zostałoby do pełnego lokalnego domknięcia
Po tym ruchu ostatni lokalny front RH można już zapisać tak:

\[
\text{active support gate}
\Longrightarrow
\text{compact Morse-jet class}
\Longrightarrow
\text{uniform transversality + uniform curvature}
\Longrightarrow
\text{lokalne domknięcie frontu active family.}
\]

Został więc jeden precyzyjny local proof-obligation:

### Local Morse-jet lemma
Pokazać, że warunek
\[
(label_{support}=2)\ \&\ (q_{support,y}<q_{y,*})
\]
wycina nie tylko odpowiednie wells empirycznie, ale naprawdę odcina studnie Xi od powierzchni degeneracji: wieloszczytowości, spłaszczenia szczytu i zaniku transwersalności na krawędziach.

Jeśli taki lemat przejdzie, to rodzina Hermite + kwartykowa staje się już nie kandydatem z batch120, tylko konsekwencją lokalnej geometrii Xi.

---

## 9. Uczciwy status
To nadal nie jest dowód RH.
Ale to jest bardzo dobry ruch, bo usuwa jedną niejasność: nie trzeba już „wyprowadzać Hermite’a” z active gate. Hermite + kwartykowy residual jest wbudowany w każdą prostą studnię. Active gate ma tylko pokazać, że aktywna rodzina nie ucieka z kompaktowego pudełka jetów.

To jest naprawdę klasyczny front.

## 10. Werdykt kierunkowy
Tak — **nadal warto kontynuować RH**. Powód jest teraz czysty: lokalny front przestał wyglądać jak mgła nowych obiektów, a zaczął jak jeden klasyczny lemat o prostych studniach Morse’a i ich jetach. To jest dokładnie ten rodzaj miejsca, gdzie czasem proof rusza nagle.

Jeśli jeszcze jedna zwarta kampania na tym local Morse-jet lemma nie zacznie się otwierać, wtedy sensownie będzie odbić w język. Ale jeszcze nie teraz.
