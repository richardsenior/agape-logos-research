# MRK_GLOBAL_CELL_ZETA_GLUE_AND_WEIL_MEMORY_POLARIZATION_v0.22

## Werdykt

```text
PASS_GLOBAL_CELL_ZETA_GLUE_AND_WEIL_MEMORY_POLARIZATION_WITH_CLASSICAL_RH_NO_GO
```

\[
\boxed{21/21\ \mathrm{PASS}}
\]

Najważniejszy wynik:

\[
\boxed{
\text{zamknięta pamięć komórki może stać się wejściem tego samego compilera,}
\quad
\text{a relacja kilku komórek rodzi mody, których żadna nie posiada osobno.}
}
\]

Jednocześnie:

```text
CLASSICAL_RH_STATUS = NO_GLOBAL_POLARIZATION_CERTIFICATE
```

Bramka nie dowodzi klasycznej hipotezy Riemanna.

# 1. Bezpośredni świat laboratoryjny

Ukryty generator bezpośrednio zliczał punkty trzech anonimowych krzywych eliptycznych nad kolejnymi rozszerzeniami \(\mathbb F_{5^n}\), dla \(n=1,\ldots,7\). Generator nie używał rekurencji Frobeniusa. Observer otrzymał jedynie trzy strumienie lokalne oraz dwa globalne readbacki złożeń.

| komórka | ślad pierwszego powrotu | pamięć \(P_1(T)\) | min. polaryzacji | błąd holdout |
|---|---:|---|---:|---:|
| CELL_7F2A | -3 | [1, 3, 5] | 0.5 | 0.00e+00 |
| CELL_31C9 | 1 | [1, -1, 5] | 0.938447 | 0.00e+00 |
| CELL_A084 | 2 | [1, -2, 5] | 0.763932 | 0.00e+00 |

Każda komórka sama skompilowała dwuwymiarową pamięć:

\[
u_n=\alpha^n+\beta^n,
\qquad
\alpha\beta=q.
\]

Jej dualna para posiada wspólny promień:

\[
|\alpha|=|\beta|=\sqrt q.
\]

# 2. Złożenie nie jest sumą

Na pierwszych dwóch komórkach observer uczył jedną naturalną regułę w bazie:

\[
1,\quad N_A,\quad N_B,\quad N_AN_B.
\]

Odzyskane współczynniki:

\[
(0, 0, 0, 1).
\]

Czyli:

\[
\boxed{N_{A\times B}(n)=N_A(n)N_B(n)}.
\]

Reguła została zamrożona i bez ponownego dopasowania użyta do złożenia trzeciej komórki. Błąd holdoutu globalnego:

\[
0.00e+00.
\]

Rozwinięcie trzech lokalnych readbacków, przy \(b_n=q^n+1\), ma postać:

\[
N_{ABC}
=b_n^3
-b_n^2(u_A+u_B+u_C)
+b_n(u_Au_B+u_Au_C+u_Bu_C)
-u_Au_Bu_C.
\]

Kolejne modele osiągnęły NRMSE:

| pamięć | NRMSE holdoutu |
|---|---:|
| tylko lokalne | 4.4024593e-05 |
| lokalne + relacje parowe | 4.1927325e-08 |
| lokalne + parowe + potrójna | 0 |

Relacja potrójna nie jest korektą kosmetyczną. Jest ostatnim członem potrzebnym do dokładnego odtworzenia całości.

# 3. Narodziny komórek relacyjnych

Dla dowolnego podzbioru rodziców \(S\) compiler tworzy:

\[
F_S=\bigotimes_{c\in S}F_c,
\qquad
\kappa_S(n)=\operatorname{Tr}(F_S^n)=\prod_{c\in S}u_c(n).
\]

| komórka relacyjna | waga | wymiar | promień | błąd holdout |
|---|---:|---:|---:|---:|
| CELL_7F2A×CELL_31C9 | 2 | 4 | 5 | 0.00e+00 |
| CELL_7F2A×CELL_A084 | 2 | 4 | 5 | 0.00e+00 |
| CELL_31C9×CELL_A084 | 2 | 4 | 5 | 0.00e+00 |
| CELL_7F2A×CELL_31C9×CELL_A084 | 3 | 8 | 11.1803 | 0.00e+00 |

Powstały trzy pamięci parowe i jedna pamięć potrójna. Pamięć \(ABC\) znika, gdy usuniemy dowolnego rodzica; nie mogłaby powstać w żadnej komórce osobno.

Jej zeta-pamięć jest determinantem:

\[
\Xi_S(T)=\det(I-TF_S)
=\exp\left(-\sum_{n\ge1}\kappa_S(n)\frac{T^n}n\right).
\]

# 4. Ta sama reguła kompiluje warstwy

Lokalny profil pamięci jednej komórki wynosi:

\[
(1,2,1).
\]

Po pierwszym złożeniu:

\[
(1,2,1)^{\ast2}=(1,4,6,4,1).
\]

Po drugim:

\[
(1,2,1)^{\ast3}=
(1, 6, 15, 20, 15, 6, 1).
\]

Observer otrzymał dokładnie:

\[
(1, 6, 15, 20, 15, 6, 1).
\]

To jest skończony, dokładny świadek warstwowego samocompilera: wynik jednego poziomu jest obiektem wejściowym tej samej reguły na poziomie następnym.

# 5. Polaryzacja pamięci Weila

Dla lokalnego śladu \(a\) i pola \(q\):

\[
F=\begin{pmatrix}0&-q\\1&a\end{pmatrix},
\qquad
U=q^{-1/2}F.
\]

Z samych danych powstaje forma:

\[
G=\begin{pmatrix}1&a/2\\a/2&q\end{pmatrix},
\qquad
U^TGU=G.
\]

Jej dodatniość jest równoważna:

\[
4q-a^2>0.
\]

Jeśli \(G>0\), znormalizowany transport jest \(G\)-ortogonalny, więc jego mody leżą na okręgu jednostkowym. Po cofnięciu normalizacji:

\[
|\lambda|=q^{1/2}.
\]

Dla komórki relacyjnej:

\[
G_S=\bigotimes_{c\in S}G_c,
\qquad
U_S=\bigotimes_{c\in S}U_c,
\]

więc:

\[
U_S^TG_SU_S=G_S,
\qquad
|\lambda_S|=q^{|S|/2}.
\]

Najmniejsza wartość własna globalnej polaryzacji:

\[
0.358454929.
\]

Maksymalny defekt jej niezmienniczości:

\[
1.48e-14.
\]

## Dualność bez dodatniości — NO-GO

Kontrola zachowała determinant \(q\), a więc reciprocalną dualność, lecz użyła śladu \(a=5\). Najmniejsza wartość własna formy wyniosła:

\[
-0.201562<0.
\]

Mody wyszły poza okrąg wagi. Zatem:

\[
\boxed{
\text{dualność mówi, które mody są partnerami;}
\quad
\text{dodatnia polaryzacja mówi, dlaczego partnerzy pozostają na właściwej skali.}
}
\]

# 6. Globalna zeta

Pełna pamięć trzykomórkowego świata ma postać naprzemiennego determinantu:

\[
Z_X(T)=\prod_{k=0}^6
\det(I-TF_k)^{(-1)^{k+1}}.
\]

Warstwy \(F_k\) nie są wpisane osobno. Rodzą się przez rekurencyjne złożenie lokalnych warstw. Ich ślady dokładnie odtworzyły bezpośrednio zliczone punkty globalnego świata dla wszystkich siedmiu windingów.

W języku MRK:

```text
lokalne komórki
→ pamięci dualne
→ pamięci relacji par
→ pamięć relacji relacji
→ warstwy globalne
→ globalna zeta
```

# 7. Komórka archimedesowa

Dla klasycznej funkcji Riemanna surowa \(\zeta(s)\) nie jest sama symetryczna pod \(s\mapsto1-s\). Dopiero ukończenie:

\[
\xi(s)=\frac12s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s)
\]

spełnia:

\[
\xi(s)=\xi(1-s).
\]

Największy zmierzony defekt ukończonej dualności:

\[
6.84e-51.
\]

Najmniejszy defekt surowej zety w tych samych punktach:

\[
0.647256.
\]

To pokazuje, że pamięć komórek pierwszych nie jest pełnym globalnym obiektem. Sklejenie wymaga także miejsca archimedesowego.

# 8. Zera jako globalna pamięć pierwszych

Obcięta formuła jawna dawała:

| dodatnie zera | RMSE \(\psi\) | korelacja fluktuacji | \(R^2\) |
|---:|---:|---:|---:|
| 5 | 1.635799 | 0.633141 | 0.394911 |
| 20 | 1.198406 | 0.821839 | 0.675236 |
| 50 | 0.886360 | 0.906911 | 0.822344 |
| 100 | 0.619321 | 0.955699 | 0.913266 |

To nie jest nowy wynik. Jest kontrolą słownika MRK:

\[
\boxed{
\text{pierwsze i ich potęgi są pamięcią lokalnych windingów,}
\quad
\text{a zera są globalnymi modami całego sklejenia.}
}
\]

# 9. Dlaczego to nie jest dowód RH

Równanie funkcyjne klasycznej \(\xi\) wyznacza centrum:

\[
\operatorname{Re}s=\frac12.
\]

Bramka nie skonstruowała jednak kanonicznej, dodatniej globalnej formy na pełnej przestrzeni legalnych funkcji testowych, której dodatniość byłaby kryterium Weila dla RH. Testy skończone nie mogą zastąpić warunku „dla wszystkich funkcji”.

Dlatego:

```text
NO_GLOBAL_POLARIZATION_CERTIFICATE
```

Najkrócej:

\[
\boxed{
\text{nad ciałami skończonymi znaleźliśmy dokładny samocompiler i polaryzację;}
\quad
\text{dla klasycznej zety nadal brakuje kanonicznej globalnej geometrii.}
}
\]

# 10. Kontrole

- rozłączna suma wybrała regułę `DIRECT_SUM` i nie urodziła fałszywej komórki relacyjnej;
- przetasowana relacja miała błąd holdoutu `4.18347` i została odrzucona;
- dualność bez dodatniej polaryzacji została odrzucona;
- zmiany chartu: `32/32 PASS`;
- maksymalny błąd widma po zmianie chartu: `4.29e-14`.

# 11. Uczciwa teza publikacyjna

Bramka pozwala powiedzieć:

> W dokładnym modelu arytmetycznym nad ciałem skończonym lokalne pamięci Frobeniusa mogą być rekurencyjnie sklejane przez tensorową regułę. Złożenie tworzy nowe komórki spektralne niewystępujące w rodzicach, a dodatnia niezmiennicza polaryzacja umieszcza ich mody na okręgach wynikających z wag. Ten sam formalizm rekonstruuje pełną zetę produktu trzech krzywych z bezpośrednich zliczeń punktów.

Nie pozwala powiedzieć:

> MRK dowodzi klasycznej hipotezy Riemanna albo że rzeczywistość fizyczna musi być takim compilerem.

# Źródła matematyczne

- NIST DLMF, functional equation i \(\xi\): https://dlmf.nist.gov/25.4
- NIST DLMF, zera i linia krytyczna: https://dlmf.nist.gov/25.10
- E. Bombieri, oficjalny opis RH i kryterium Weila: https://www.claymath.org/wp-content/uploads/2022/05/riemann.pdf
- J. S. Milne, RH nad ciałami skończonymi: https://www.jmilne.org/math/xnotes/pRH.html
