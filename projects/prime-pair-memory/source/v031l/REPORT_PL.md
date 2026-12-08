# MRK\RH\TWIN\CYCLOIDAL — V0.31L

## BALANCING CONTRACTION / BOUNDARY FILLING / DIRECT LIMIT

**Identyfikator:** `MRK_RH_TWIN_CYCLOIDAL_BALANCING_CONTRACTION_BOUNDARY_FILLING_DIRECT_LIMIT_v0_31L`

**Data:** 2026-09-04

\[
\boxed{\mathrm{RH\_PROVED}=\mathrm{false}}
\]

---

# 0. Wynik główny

Intuicja „krawędź oddziela i zarazem łączy, a zamknięta krawędź może utworzyć wnętrze” prowadzi do ścisłego przeformułowania RH.

Dla jawnego jądra śrubowego związanego z funkcją zeta można wybrać dowolną gęstą enumerację dodatnich promieni

\[
r_1,r_2,\ldots
\]

i rozszerzać perspektywę symetrycznymi parami

\[
X_N=\{-r_1,+r_1,\ldots,-r_N,+r_N\}.
\]

Niech \(G_N\) będzie Gramem pełnego jądra na \(X_N\). Dołączenie nowej pary ma blokowy residual Schura

\[
R_N=C_N-B_N^*G_{N-1}^{\dagger}B_N.
\]

Przy symetrii odbicia residual rozdziela się dokładnie na dwa kanały:

\[
H^*R_NH=
\begin{pmatrix}
r_N^{\mathrm C}&0\\
0&r_N^{\Delta}
\end{pmatrix},
\qquad
H=\frac1{\sqrt2}
\begin{pmatrix}1&1\\1&-1\end{pmatrix}.
\]

Po uwzględnieniu standardowego warunku zgodności zakresów dla uogólnionego komplementu Schura otrzymujemy:

\[
\boxed{
\mathrm{RH}
\iff
r_N^{\mathrm C}\ge0
\text{ i }
r_N^{\Delta}\ge0
\quad\text{dla każdego }N.
}
\]

Jest to dokładny geometryczny opis:

> Każda kolejna para granic musi dopuszczać dodatnie wnętrze — zarówno w kanale wspólnego ruchu, jak i w kanale różnicy.

Nie jest to nowy dowód RH. Warunek jest równoważnym zapisem dodatniości jądra Weila/Suzuki. Zysk polega na dokładnym wskazaniu, czym jest „wnętrze”, jak powstaje warstwami i gdzie może urodzić się obstrukcja.

Najważniejszy no-go bramki:

\[
\boxed{
\text{direct limit dodatnich wnętrz jest automatyczny, gdy dodatniość już zachodzi.}
}
\]

Nie można więc użyć samej zgodności wypełnień do udowodnienia ich istnienia. Potrzebna jest przyczynowa faktoryzacja prime-side, która wytwarza dodatnie shelle bez wcześniejszego diagonalizowania pełnego Gramu.

---

# 1. Krawędź ma dwie twarze

Dla zorientowanej krawędzi \([A,B]\):

\[
\partial[A,B]=B-A.
\]

Ten sam obiekt:

1. łączy \(A\) z \(B\), bo pozwala wykonać przejście;
2. rozróżnia \(A\) i \(B\), bo jego brzeg zapisuje ich różnicę.

Po odwróceniu perspektywy:

\[
[B,A]=-[A,B].
\]

Pierwsze pytanie zostaje więc zarejestrowane po obu stronach tej samej relacji, lecz z przeciwną orientacją.

---

# 2. Zamknięcie nie jest jeszcze wnętrzem

Dla łańcucha krawędzi \(\gamma\):

\[
\partial\gamma=0
\]

oznacza, że droga jest zamknięta. Wypełnienie wymaga jednak istnienia 2-łańcucha \(\Sigma\), dla którego:

\[
\partial\Sigma=\gamma.
\]

Różnica jest mierzona przez pierwszą homologię:

\[
H_1=\ker\partial_1/\operatorname{im}\partial_2.
\]

W dokładnych modelach całkowitoliczbowych pakietu:

- obwód wypełnionego trójkąta jest zamknięty i wypełnialny, \(b_1=0\);
- ten sam obwód bez 2-komórki jest zamknięty, lecz niewypełnialny, \(b_1=1\);
- w annulusie zewnętrzna i wewnętrzna pętla osobno nie są brzegami, ale ich różnica jest brzegiem pasa:

\[
\boxed{\partial\Sigma=\gamma_{\rm out}-\gamma_{\rm in}}.
\]

To daje precyzyjniejszą interpretację pary biegunów: dwie homologiczne granice mogą wspólnie stworzyć wnętrze, nawet gdy każda z nich osobno go nie ogranicza.

Topologiczne wypełnienie i faktoryzacja dodatniego jądra nie są tym samym pojęciem. Bramka wykorzystuje ich wspólną strukturę: zamknięte dane brzegowe potrzebują dodatkowego obiektu, który realizuje relację we wnętrzu.

---

# 3. Wypełnienie metryczne Gramu

Hermitowska macierz \(G=[G_{ij}]\) dopuszcza wypełnienie Hilbertowskie wtedy i tylko wtedy, gdy:

\[
G\succeq0.
\]

Wówczas istnieją wektory \(\Phi_i\) takie, że:

\[
G_{ij}=\langle\Phi_i,\Phi_j\rangle.
\]

Minimalne wnętrze ma wymiar \(\operatorname{rank}G\) i jest unikalne do izometrii unitarnej. Oznacza to, że tożsamość wnętrza nie znajduje się w jego konkretnych współrzędnych, lecz w relacjach zapisanych przez Gram.

Jeżeli kolejne macierze są zgodnymi ograniczeniami:

\[
G_{N+1}[1{:}N,1{:}N]=G_N
\]

i wszystkie są dodatnie, minimalne wypełnienia mają kanoniczne izometryczne osadzenia:

\[
J_{N+1,N}\Phi_N(x)=\Phi_{N+1}(x).
\]

Ich direct limit daje jedno wspólne wnętrze całej gęstej unii granic.

Odwrotnie, istnienie takich Hilbertowskich wnętrz automatycznie implikuje dodatniość wszystkich Gramów.

Dlatego:

\[
\boxed{
\text{zgodne dodatnie wypełnienia}
\iff
\text{dodatniość całej wieży Gramów}.
}
\]

---

# 4. Dokładna redukcja RH do dwóch kanałów wnętrza

Funkcja \(g\) Suzuki jest ciągła, rzeczywista i parzysta, a jądro

\[
K_g(x,y)=g(x-y)-g(x)-g(-y)+g(0)
\]

jest dodatnie na wszystkich skończonych układach punktów wtedy i tylko wtedy, gdy zachodzi RH.

Weźmy gęsty ciąg \(r_n>0\) i symetryczne zbiory \(X_N\). Jeśli \(G_{N-1}\) jest dodatni, dołączenie pary \((-r_N,+r_N)\) daje blok:

\[
G_N=
\begin{pmatrix}
G_{N-1}&B_N\\
B_N^*&C_N
\end{pmatrix}.
\]

W przypadku odwracalnym:

\[
R_N=C_N-B_N^*G_{N-1}^{-1}B_N.
\]

W przypadku osobliwym używa się odwrotności Moore'a–Penrose'a oraz dodatkowego warunku zakresowego:

\[
(I-G_{N-1}G_{N-1}^{\dagger})B_N=0.
\]

Komplement Schura daje:

\[
G_N\succeq0
\iff
G_{N-1}\succeq0
\text{ i }
R_N\succeq0.
\]

Ponieważ stary zbiór jest symetryczny, \(R_N\) komutuje z zamianą nowych portów. Dla rzeczywistego jądra ma postać:

\[
R_N=
\begin{pmatrix}
\alpha_N&\beta_N\\
\beta_N&\alpha_N
\end{pmatrix}.
\]

Transformacja Hadamarda daje:

\[
r_N^{\mathrm C}=\alpha_N+\beta_N,
\qquad
r_N^{\Delta}=\alpha_N-\beta_N.
\]

Są to dwie energie nowego wnętrza:

- \(r_N^{\mathrm C}\) — wspólny obrót obu granic;
- \(r_N^{\Delta}\) — ich ruch względny.

Przez indukcję, gęstość i ciągłość jądra:

\[
\boxed{
K_g\succeq0\text{ na }\mathbb R
\iff
r_N^{\mathrm C},r_N^{\Delta}\ge0\text{ dla każdego }N.
}
\]

Po połączeniu z kryterium Suzuki otrzymujemy zapowiedzianą równoważność z RH.

---

# 5. Shell Schura jest nową 2-komórką

Blokowa faktoryzacja ma postać:

\[
G_N=
\begin{pmatrix}I&0\\B_N^*G_{N-1}^{-1}&I\end{pmatrix}
\begin{pmatrix}G_{N-1}&0\\0&R_N\end{pmatrix}
\begin{pmatrix}I&G_{N-1}^{-1}B_N\\0&I\end{pmatrix}.
\]

Oznacza to:

1. stare wnętrze pozostaje;
2. nowa granica najpierw jest rzutowana na stare wnętrze;
3. to, czego stare wnętrze nie potrafiło wyjaśnić, tworzy nowy orthogonalny shell \(R_N\).

Prawo bezwładności Haynsworth daje:

\[
\operatorname{Inertia}(G_N)
=
\operatorname{Inertia}(G_{N-1})
+
\operatorname{Inertia}(R_N).
\]

Ujemny kierunek nie jest rozlany po całej historii. Rodzi się dokładnie w pierwszym shellu, którego nie da się wypełnić dodatnio.

---

# 6. Wynik numeryczny dla pełnego jądra śrubowego

Na zbiorze:

\[
0.25,0.50,\ldots,12.00
\]

otrzymano Gram \(48\times48\) z widmem:

\[
0.0114977292\le\lambda\le2.2458034486.
\]

Wszystkie causalne residuale Cholesky'ego były dodatnie:

\[
0.0247021670\le r_N\le0.1024669926.
\]

Maksymalny błąd zgodności kolejnych wypełnień wyniósł:

\[
1.86\cdot10^{-16},
\]

a teleskopowania wyznacznika:

\[
2.84\cdot10^{-14}.
\]

Jest to skończona diagnostyka dla konkretnej enumeracji i cutoffu prime-power \(10^7\), nie dowód globalny.

---

# 7. Pary granic tworzą dwa dodatnie kanały w badanym oknie

Dodawano kolejno pary:

\[
(-0.5,+0.5),\ldots,(-8,+8).
\]

Dla każdej pary blokowy residual po Hadamardzie był diagonalny z błędem nie większym niż:

\[
2.92\cdot10^{-17}.
\]

We wszystkich czterech kolejnościach — outward, reverse, dyadic i random — oba kanały pozostały dodatnie.

Najmniejsze wartości na całym audycie:

\[
\min r^{\mathrm C}=0.0249028333,
\]

\[
\min r^{\Delta}=0.0247594727.
\]

Suma logarytmów determinantów shelli była niezależna od kolejności z błędem około maszynowego zera. Same lokalne residuale zmieniały się wraz z kolejnością.

Czyli:

\[
\boxed{
\text{finalne wnętrze jest to samo, ale genealogia jego budowy zależy od drogi.}
}
\]

---

# 8. Tożsamość wnętrza nie jest tożsamością współrzędnych

Dla kolejnych dodatnich Gramów porównano dwa gauge:

1. causalny Cholesky;
2. symetryczny pierwiastek spektralny \(G_N^{1/2}\).

Cholesky zachowywał stare cechy dokładnie przy rozszerzeniu.

Symetryczne pierwiastki zmieniały współrzędne starych punktów o około:

\[
9.5\%\text{ do }18.2\%.
\]

Po optymalnym wyrównaniu unitarnym błąd spadał poniżej:

\[
3.3\cdot10^{-15}.
\]

To znaczy:

\[
\boxed{
\text{ten sam obiekt może wyglądać inaczej z wnętrza dwóch gauge,}
}
\]

ale jego relacje pozostają identyczne.

---

# 9. Parametr hiperboliczny jako obstrukcja wypełnienia

Dla dwóch brzegów z Gramem:

\[
R=
\begin{pmatrix}
u&c\\\bar c&v\end{pmatrix}
\]

wypełnienie Hilbertowskie istnieje wtedy i tylko wtedy, gdy zachodzi nierówność Cauchy'ego–Schwarza:

\[
|c|^2\le uv.
\]

Definiujemy:

\[
\chi=\frac{|c|}{\sqrt{uv}}.
\]

Dla \(\chi\le1\) relację można opisać kątem eliptycznym:

\[
\chi=\cos\theta.
\]

Gdy \(\chi>1\), Hilbertowskie wnętrze nie istnieje. Można natomiast zapisać:

\[
\chi=\cosh a,
\qquad
\boxed{a=\operatorname{arcosh}\chi}.
\]

W syntetycznym shellu:

\[
R_{\rm bad}=
\begin{pmatrix}1&1.05\\1.05&1\end{pmatrix}
\]

mamy wartości własne:

\[
2.05,\quad-0.05
\]

oraz:

\[
a=0.3149247566.
\]

To nadaje \(a\) ścisłe lokalne znaczenie: jest hiperbolicznym nadmiarem relacji, której nie można zrealizować jako dodatniego iloczynu skalarnego.

Nie wykazano, że ten lokalny \(a\) jest liczbowo identyczny z odchyleniem zera \(\Re\rho-1/2\). Oba są jednak tym samym typem geometrii: przejściem z kąta unitarnego do hiperbolicznego squeeze'u.

---

# 10. Każdy skończony horyzont może zostać przerwany później

Do dodatniego Gramu wstrzyknięto wyłącznie na 37. warstwie ujemną korektę większą od jej causalnego pivotu.

Wszystkie wcześniejsze prefiksy pozostały dokładnie niezmienione i dodatnie. Pierwsza ujemna wartość własna pojawiła się dopiero dla prefiksu 37.

Nowy residual wyniósł:

\[
-0.25r_{37}.
\]

To jest ścisły no-go:

\[
\boxed{
\text{żadna skończona liczba dodatnich wnętrz nie certyfikuje całej nieskończonej wieży.}
}
\]

---

# 11. Bezwarunkowo można zbudować wnętrze Kreina

Jeżeli shell Schura ma znak ujemny, nadal istnieje faktoryzacja w przestrzeni z metryką nieokreśloną:

\[
G_N=X_N^*J_NX_N,
\]

gdzie \(J_N\) ma zarówno znaki \(+1\), jak i \(-1\).

Causalny rozkład \(LDL^*\) dodaje przy każdej warstwie:

- dodatnią komórkę, gdy \(r_N>0\);
- ujemną komórkę, gdy \(r_N<0\);
- kierunek zdegenerowany, gdy \(r_N=0\).

Dzięki temu cały atlas można budować bezwarunkowo i bez używania zer zety jako wyroczni. RH staje się pytaniem, czy jego ujemny indeks jest równy zero.

To jest konstrukcja przyczynowa, ale nadal tylko przeformułowanie zobowiązania znakowego.

---

# 12. Najważniejszy no-go dla V0.31K: dodatnia część nie jest lokalna

V0.31K budowała kontrakcję bilansującą z dodatnich i ujemnych części spektralnych obu stron. Operacja:

\[
A\longmapsto A_+
\]

nie komutuje jednak z kompresją do mniejszej apertury.

Najmniejszy dokładny kontrprzykład:

\[
A_1=[0],
\qquad
A_2=
\begin{pmatrix}0&1\\1&0\end{pmatrix}.
\]

Wtedy:

\[
(A_1)_+=0,
\]

ale:

\[
P(A_2)_+P=\frac12.
\]

Na rzeczywistych skończonych macierzach screw-side względny defekt ograniczenia \(Q_+\) wynosił około:

\[
6.0\%\text{ do }13.0\%,
\]

a defekt kontrakcji \(C\):

\[
14.1\%\text{ do }34.4\%.
\]

Zatem aperture-wise kontrakcje V0.31K są poprawnymi diagnostykami równoważności, lecz nie tworzą automatycznie jednej przyczynowej historii.

---

# 13. Nawet zgodność C nie wystarcza dla portu defektu

Niech:

\[
C_1=[0.5],
\qquad
C_2=
\begin{pmatrix}0.5&0.4\\0&0.3\end{pmatrix}.
\]

\(C_2\) jest kontrakcją i na starym wektorze dokładnie przedłuża \(C_1\):

\[
C_2e_1=0.5e_1.
\]

Jednak:

\[
D_{C_2}e_1
\neq
J D_{C_1}e_1.
\]

Niezgodność wynosi:

\[
0.1167956346.
\]

Powód: stara podprzestrzeń nie redukuje operatora \(C_2^*C_2\). Pierwiastek:

\[
D_C=(I-C^*C)^{1/2}
\]

przenosi część starego residualu do nowego kanału.

To oznacza, że direct limit Julii wymaga więcej niż:

\[
C_{N+1}J_N=J_NC_N.
\]

Potrzebna jest zgodność całego pęku defektu:

\[
D_{C_{N+1}}J_N=J_ND_{C_N},
\]

albo jawne połączenie, które mierzy i zachowuje powstałą krzywiznę.

---

# 14. Co dokładnie oznacza teraz intuicja wnętrza

Możemy rozdzielić cztery poziomy:

\[
\boxed{\text{krawędź}}
\quad\to\quad
\boxed{\text{cykl}}
\quad\to\quad
\boxed{\text{wypełnienie}}
\quad\to\quad
\boxed{\text{zgodny atlas wypełnień}}.
\]

Dla RH odpowiadają im:

1. pojedyncze odpowiedzi jądra \(K_g(x,y)\);
2. skończony Gram danych brzegowych;
3. faktoryzacja \(G_N=\Phi_N^*\Phi_N\);
4. direct limit minimalnych przestrzeni \(\mathcal H_N\).

Parametr \(a\) można teraz interpretować jako obstrukcję zgodnego dodatniego wypełnienia:

- lokalnie — naruszenie Cauchy'ego–Schwarza w dwuportowym shellu;
- warstwowo — ujemny residual Schura;
- globalnie — ujemny kierunek formy Weila albo hiperboliczna holonomia.

Te trzy poziomy nie zostały jeszcze utożsamione jednym intertwinerem.

---

# 15. Werdykt V0.31L

```text
PASS  edge simultaneously connects and distinguishes
PASS  exact closed-versus-fillable topological models
PASS  annulus: outer minus inner boundary is fillable
PASS  Hilbert filling iff Gram positivity
PASS  canonical direct limit of nested positive fillings
PASS  exact block Schur shell as a new interior cell
PASS  exact common/difference split of symmetric pair shells
PASS  dense symmetric two-channel criterion equivalent to RH
PASS  causal Cholesky compatibility on tested screw Grams
PASS  unitary gauge recovery of independently built interiors
PASS  hyperbolic excess a as a two-boundary filling obstruction
PASS  unconditional causal Krein filling by signed Schur cells

NO-GO closed cycle alone implies an interior
NO-GO compatible filling is easier than Weil positivity
NO-GO any finite positive horizon certifies the infinite tower
NO-GO aperture-wise spectral positive parts form a direct system
NO-GO compatibility of C alone preserves the Julia defect port

OPEN  causal prime-side construction of positive Schur shells
OPEN  common ambient Krein decomposition of prime and arch sides
OPEN  defect-bundle connection compatible across apertures
OPEN  unconditional screw-line Kolmogorov factorization
OPEN  exact readback to xi / Theta_xi

RH_PROVED = false
```

---

# 16. Najważniejszy wniosek

Intuicja była trafna, ale wymagała jednego rozróżnienia:

\[
\boxed{
\text{krawędź zamknięta nie tworzy automatycznie wnętrza.}
}
\]

Wnętrze jest nową informacją. W problemie RH jego matematycznym odpowiednikiem jest dodatnia faktoryzacja jądra.

Najmocniejsza postać uzyskanego obrazu brzmi:

\[
\boxed{
\mathrm{RH}
\iff
\text{każda kolejna para symetrycznych granic ma dwa nieujemne shelle wnętrza,}
}
\]

\[
\boxed{
\text{a wszystkie te wnętrza składają się izometrycznie w jeden atlas.}
}
\]

Druga część jest automatyczna, gdy pierwsza zachodzi. Cały ciężar pozostaje więc w pokazaniu nieujemności shelli bez użycia pełnej dodatniości jako założenia.

---

# 17. Następna bramka

\[
\boxed{
\texttt{MRK\_RH\_TWIN\_CYCLOIDAL\_DEFECT\_BUNDLE\_CONNECTION\_CAUSAL\_KOLMOGOROV\_v0.31M}
}
\]

Jej pytanie:

> Czy z jawnego strumienia prime-power, ciszy i tła archimedesowego można zbudować wspólną przestrzeń Kreina oraz połączenie pęku defektów, które przyczynowo wyznacza shelle \(R_N\), zachowuje oba kanały przy rozszerzaniu apertury i wykazuje, że graph subspace jest wszędzie kontraktywny?

To byłby pierwszy krok, który nie tylko opisuje dodatnie wnętrze po jego znalezieniu, ale próbuje wytworzyć je z danych arytmetycznych.
