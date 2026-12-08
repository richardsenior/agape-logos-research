# Kluczowe równania v0.31B

## Zwarte łoże Bruna

\[
B_2=\sum_{p,p+2\in\mathbb P}\left(\frac1p+\frac1{p+2}\right)<\infty,
\qquad
J_T=\operatorname{diag}(p^{-1/2},(p+2)^{-1/2}).
\]

\[
J_T\in\mathcal S_2,
\qquad
J_T^2\in\mathcal S_1.
\]

## Stan log-Eulera i jego pochodna

\[
f_{p,m}(s)=\frac{p^{-ms}}{m},
\qquad
-\partial_s f_{p,m}(s)=(\log p)p^{-ms}.
\]

\[
\|f_{1/2+it}\|^2
=\sum_{p\in T}\operatorname{Li}_2(1/p)<\infty,
\]

ale Brun sam nie rozstrzyga

\[
\sum_{p\in T}\frac{(\log p)^2}{p-1}.
\]

## Dokładny dwuport ξ

Dla \(s=1/2-iz\):

\[
E_+(z)=\xi(s)+\xi'(s),
\qquad
E_-(z)=\xi(s)-\xi'(s)=E_+^{\#}(z).
\]

\[
\xi=\frac{E_++E_-}{2},
\qquad
\xi'=\frac{E_+-E_-}{2}.
\]

\[
\Theta_\xi(z)=\frac{E_-(z)}{E_+(z)},
\qquad
\frac{1-\Theta_\xi}{1+\Theta_\xi}=\frac{\xi'}{\xi}.
\]

\[
|E_+|^2-|E_-|^2=4\operatorname{Re}(\xi\,\overline{\xi'})
=4|\xi|^2\operatorname{Re}\frac{\xi'}{\xi}.
\]

Znane kryterium:

\[
RH
\iff E_+\ \text{jest Hermite'a--Biehlera}
\iff \Theta_\xi\ \text{jest meromorficzną funkcją wewnętrzną w }\mathbb C_+.
\]

## Echo między bramami

\[
A(x)=\sum_{n\le x}\frac{\Lambda(n)}n,
\qquad
h(x)=\log x-A(x).
\]

\[
r_j=\log\frac{c_{j+1}}{c_j}-\big(A(c_{j+1})-A(c_j)\big)
=h(c_{j+1})-h(c_j).
\]

## Kanapka Bruna

\[
K=J_TWJ_T,
\qquad
W\in\mathcal B(\mathcal H)
\Longrightarrow
K\in\mathcal S_1,
\]

\[
\|K\|_1\le \|J_T\|_2^2\,\|W\|.
\]

Ograniczoność \(W\) jest warunkiem istotnym: dla
\(W=\operatorname{diag}(1/b_j)\) dostajemy \(J_TWJ_T=I\).
