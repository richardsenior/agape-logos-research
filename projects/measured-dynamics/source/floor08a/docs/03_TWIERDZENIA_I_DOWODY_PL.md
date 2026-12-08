# 3. Twierdzenia i dowody MRK v0.8A

## Twierdzenie 8.1 — nowość projekcyjna

Niech `W` ma pełny rank kolumnowy, a

\[
P_W=W(W^\top W)^{-1}W^\top.
\]

Wtedy dla

\[
\widetilde Z=(I-P_W)Z
\]

zachodzi

\[
W^\top\widetilde Z=0.
\]

**Dowód.** `W^T(I-P_W)=W^T-W^TW(W^TW)^{-1}W^T=0`. W implementacji użyto ridge, dlatego równość jest przybliżona. Certyfikat dał znormalizowany błąd `3.62e-10`.

## Twierdzenie 8.2 — kowariancja cykliczna liftu

Dla operatora przesunięcia `S` na ringu:

\[
\mathcal R(Sz)=S\mathcal R(z).
\]

**Uzasadnienie.** Każdy składnik `R` jest zbudowany z tych samych lokalnych przesunięć `k±1`, `k+2`, iloczynów punktowych i centrowania, które komutują z `S`. Błąd numeryczny certyfikatu: `2.78e-16`.

## Twierdzenie 8.3 — redundancja nie rodzi wymiaru

Jeżeli kandydacka oś `q` należy do span-u istniejącego designu `X`, to

\[
\operatorname{rank}[X,q]=\operatorname{rank}X.
\]

Nie może być świadkiem algebraicznie nowego wymiaru.

## Twierdzenie 8.4 — minimalność osiowa

Jeżeli model rangi `r` przechodzi holdout, lecz dla pewnego `j`

\[
L(M_{r\setminus j})=L(M_r),
\]

to oś `j` nie jest konieczna w badanej klasie odczytu.

Odwrotność wymaga jawnych założeń: dodatni witness pokazuje konieczność względem klasy konkurentów i danego rozkładu, nie ontologiczną konieczność w każdej możliwej reprezentacji.

## Twierdzenie 8.5 — stabilna podprzestrzeń przy niejednoznacznej bazie

Dla `\sigma_1=\sigma_2` każdy obrót ortogonalny w dwuwymiarowej podprzestrzeni singularnej jest równie poprawną bazą. Dlatego można jednoznacznie certyfikować rangę 2 bez jednoznacznego nazywania osi 1 i 2.

Kontrola v0.8A:

\[
\sigma_2/\sigma_1=0.999513,
\]

\[
\operatorname{median}\cos(\mathcal S,\widehat{\mathcal S})=0.999995,
\]

ale mediana najlepszego dopasowania konkretnych osi wyniosła `0.926593`. Poprawna decyzja: konieczna podprzestrzeń rangi 2, baza osi niejednoznaczna.

## Twierdzenie 8.6 — holdout nie może naprawić braku certyfikatu development

Jeżeli algorytm selection nie otrzymuje holdoutu jako argumentu, a każda późniejsza diagnostyka jest zapisywana `accepted=false`, dodatni wynik holdoutu nie może logicznie zmienić wcześniejszej decyzji. Jest to własność procedury, nie własność danych.

## Zobowiązanie otwarte 8.O1

Należy znaleźć lub nauczyć relacyjny lift, który na danych pomiarowych przejdzie jednocześnie:

- niezmienniczość środowiskową;
- matched-random;
- topology-destroyed;
- axiswise holdout;
- continuous free-run;
- transfer między systemami.

v0.8A nie spełnia tego zobowiązania na surowych danych.
