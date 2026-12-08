# Histereza z przedziału, nie z dwóch progów

Jeżeli zmierzona odpowiedź ma błąd operatorowy nie większy niż `δ`, to z nierówności Weyla:

\[
\max(0,\widehat\sigma_i-\delta)
\leq\sigma_i
\leq\widehat\sigma_i+\delta.
\]

Dla residualu o promieniu `r_E` powstają granice utraty przyszłości:

\[
\underline L=r_E\underline\sigma_{min},
\qquad
\overline L=r_E\overline\sigma_{max}.
\]

Reguła:

\[
\underline L>\rho_H\Rightarrow REOPEN,
\]

\[
\overline L\leq\rho_H\Rightarrow SEAL/RESEAL,
\]

\[
\underline L\leq\rho_H<\overline L\Rightarrow HOLD.
\]

W `HOLD` pozostaje stan poprzedni. Dzięki temu ta sama niepewność nie powoduje migotania.
