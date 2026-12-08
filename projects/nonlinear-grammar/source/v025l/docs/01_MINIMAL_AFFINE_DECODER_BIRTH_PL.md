# Minimalne narodziny dekodera afinicznego

Dla mapy 2D:

\[
D(x)=Mx+b
\]

istnieje sześć parametrów. Jeżeli rząd punktów rozszerzonych \([x_1,x_2,1]\) wynosi \(r\), liczba nierozstrzygniętych parametrów wynosi:

\[
6-2r=2(3-r).
\]

Dlatego trzy niekolinearne wspólne returny identyfikują jedną mapę afiniczną, podczas gdy dowolna liczba returnów na jednej prostej pozostawia dwa stopnie swobody.

W v0.25J scheduler nie liczy wiadomości. Wybiera zdarzenia zwiększające rząd. Decodera nie można zapieczętować przed osiągnięciem rzędu trzy, przejściem niezależnego holdout i sprawdzeniem nieosobliwości.
