# Formalizacja łańcucha residualu MRK v0.4

## 1. Residual jako obstrukcja klasy modelu

Dla klasy \(M\):

\[
r_M=y-F_M(u,y_{0:I-1}).
\]

Nie pytamy wyłącznie „jaki kształt ma \(r_M\)?”, lecz:

\[
\text{która legalna operacja }a\text{ powoduje stabilne zmniejszenie }L(r_{a[M]})?
\]

Typem operacyjnym jest pierwsza operacja w certyfikowanym łańcuchu, która usuwa dany składnik niedomknięcia.

## 2. Łańcuch

\[
M_0\xrightarrow{a_0}M_1\xrightarrow{a_1}\cdots\xrightarrow{a_{K-1}}M_K.
\]

Każdy krok zmienia dokładnie jeden rodzaj dostępnej relacji:

- informację zewnętrzną;
- lokalną rozdzielczość;
- głębokość pamięci;
- rozgałęzienie atlasu;
- pamięć cyklu.

Residual po kroku \(k\):

\[
r_k=y-\widehat y_{M_k}.
\]

Nie zakłada się ortogonalności składników residualu. Z tego powodu kolejność operacji ma znaczenie.

## 3. Minimalność względem biblioteki

Łańcuch jest minimalny wyłącznie względem:

1. bieżącej skończonej biblioteki;
2. kolejności zależności typów;
3. zamrożonego progu straty;
4. zachłannej reguły wyboru.

Nie jest globalnie minimalny pośród wszystkich możliwych modeli matematycznych.

## 4. Swoistość matched control

Dla operacji \(a\) kontrola \(a^\circ\) zachowuje porównywalny rozmiar reprezentacji, ale usuwa badaną orientację/znaczenie. Warunek

\[
L(a[M])<L(a^\circ[M])
\]

w wielu oknach wyklucza najprostszą interpretację „pomogło tylko więcej cech”. Nie wyklucza wszystkich alternatywnych baz.

## 5. Transfer

Rozpoznanie lokalne:

\[
\operatorname{Accept}_{\rm dev}(a\mid M)=1.
\]

Rozpoznanie transferowalne:

\[
\operatorname{Accept}_{\rm dev}(a\mid M)=1
\quad\land\quad
\Gamma_{\rm ext}(a)\ge\tau.
\]

Cascaded Tanks dostarcza przykład:

\[
\operatorname{Accept}_{\rm dev}(\texttt{BRANCH})=1,
\]

ale

\[
\Gamma_{\rm ext}(\texttt{BRANCH})<0.
\]

Zatem typ lokalny i typ niezmienniczy nie są tym samym pojęciem.

## 6. Rozszerzona definicja samorozpoznania

Po v0.4 strukturę można nazwać samorozpoznającą residual w sensie operacyjnym dopiero, gdy spełnia:

\[
\mathsf{SR}(a)=
\mathsf{Closure}(a)
\land
\mathsf{Specificity}(a,a^\circ)
\land
\mathsf{EnvironmentInvariance}(a).
\]

v0.2 ustanowiło `Closure`, v0.3 rozszerzenie gramatyki, a v0.4 pokazuje konieczność `EnvironmentInvariance`.

## 7. Związek z pamięcią cyklu

`CYCLE` jest skończenie wymiarowym obserwatorem historii:

\[
z_{t+1}=\Psi(z_t,u_t,y_t,\Delta u_t,\Delta y_t),
\]

którego współrzędne obejmują między innymi orientowane pole

\[
a_t=\alpha a_{t-1}+(1-\alpha)
(u_{t-1}\Delta y_t-y_{t-1}\Delta u_t).
\]

Wyrażenie zmienia znak przy odwróceniu orientacji pętli. Dopasowana kontrola używa kombinacji symetrycznej. Na Bouc–Wenie właściwa orientacja przenosi się na niezależny seed; na Silverbox nie została przyjęta.

## 8. Związek z kodem przekroju

`REFINE` odpowiada wejściu głębiej w ten sam atlas. Kod/DNA może wybierać taki lift. `PORT`, `EXTEND` i `CYCLE` nie są jednak kolejnymi literami tego samego prefiksu: zmieniają odpowiednio dostępną informację, pojemność stanu i historię obiegu.
