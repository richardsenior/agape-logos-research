# MRK RH BRUN HALF-DENSITY, DERIVATIVE TWIN PORT & INNER LOOP — v0.31B

## Werdykt

Bramka v0.31B nie dowodzi hipotezy Riemanna, ale znalazła brakujący typ struktury i bardzo wyraźnie zawęziła problem.

Najważniejszy wynik jest następujący:

\[
\boxed{
E_+(z)=\xi\!\left(\frac12-iz\right)+\xi'\!\left(\frac12-iz\right),
\qquad
E_-(z)=\xi\!\left(\frac12-iz\right)-\xi'\!\left(\frac12-iz\right)
}
\]

są dokładną parą portów „część wspólna ± różnica”, a ich współczynnik odbicia

\[
\Theta_\xi(z)=\frac{E_-(z)}{E_+(z)}
\]

spełnia

\[
\boxed{
\frac{1-\Theta_\xi(z)}{1+\Theta_\xi(z)}
=
\frac{\xi'}{\xi}\!\left(\frac12-iz\right).
}
\]

Znane twierdzenie de Brangesa/Lagariasa, w postaci użytej przez Suzukiego, mówi dokładnie:

\[
\boxed{
RH
\iff E_+\text{ należy do klasy Hermite'a--Biehlera}
\iff \Theta_\xi\text{ jest meromorficzną funkcją wewnętrzną w }\mathbb C_+.
}
\]

Czyli intuicja o pochodnej tworzącej bliźniacze odbicie nie była tylko metaforą. **Pochodna rzeczywiście tworzy dokładny drugi port funkcji \(\xi\).** Jednak o RH nie decyduje samo istnienie zwartej pętli, lecz znak przepływu przez tę pętlę:

\[
\boxed{
|E_+|^2-|E_-|^2
=4\operatorname{Re}(\xi\overline{\xi'})
=4|\xi|^2\operatorname{Re}\frac{\xi'}{\xi}.
}
\]

Na brzegu \(\operatorname{Im}z=0\), odpowiadającym \(\operatorname{Re}s=1/2\), odbicie jest bezstratne. W górnej półpłaszczyźnie potrzebna jest ścisła pasywność:

\[
|\Theta_\xi(z)|<1.
\]

To właśnie jest brakująca „orientacja” przepływu. Zwartość mówi, że struktura nie pęcznieje wymiarowo; pasywność mówi, że ukryte wnętrze nie produkuje amplitudy.

```text
RH_PROVED = false
```

---

## 1. Hipoteza sprawdzana w tej bramce

Punkt wyjścia był następujący:

1. pary bliźniacze tworzą aktualną skończoną perspektywę, ponieważ ich suma odwrotności jest skończona;
2. zawartość między kolejnymi bramami bliźniaczymi można przekształcić w kolejną skończoną warstwę;
3. warstwa niższa staje się łożem dla wyższej, a wyższa po odbiciu odtwarza niższą;
4. stabilna pętla powinna móc domknąć się tylko wokół osi \(1/2\).

Bramka sprawdzała cztery osobne pytania:

- co dokładnie daje zbieżność Bruna;
- czy pochodna pozostaje w tej samej zwartej przestrzeni;
- czy wnętrze między bramami daje się wiernie skompresować;
- jaki dokładny warunek odróżnia domknięcie na osi od symetrycznego domknięcia poza osią.

---

## 2. Warstwa Bruna rzeczywiście tworzy zwarte łoże

Niech \((p,p+2)\) przebiega wszystkie pary bliźniacze i niech

\[
b_p=\frac1p+\frac1{p+2}.
\]

Twierdzenie Bruna daje

\[
\sum_{p,p+2\in\mathbb P}b_p<\infty.
\]

Możemy więc zdefiniować dodatni operator diagonalny

\[
\mathcal B_T
=
\bigoplus_{p,p+2\in\mathbb P}
\begin{pmatrix}
1/p&0\\
0&1/(p+2)
\end{pmatrix}.
\]

Wówczas

\[
\operatorname{Tr}\mathcal B_T<\infty,
\]

czyli \(\mathcal B_T\) jest klasy śladowej, a zatem zwarty. Jego pierwiastek

\[
J_T=\mathcal B_T^{1/2}
\]

jest operatorem Hilberta--Schmidta.

To jest uczciwa matematyczna wersja zdania:

> warstwa bliźniacza nie pęcznieje; jej całkowita masa relacyjna krystalizuje się w skończonym śladzie.

### Logarytmiczny stan Eulera

Dla rodziny \(p\), nawrotu \(m\) i \(s=\sigma+it\) zdefiniowano stan

\[
f_{p,m}(s)=\frac{p^{-ms}}{m}.
\]

Przy \(\sigma=1/2\):

\[
\sum_{p\in T}\sum_{m\ge1}|f_{p,m}(1/2+it)|^2
=
\sum_{p\in T}\operatorname{Li}_2(1/p)<\infty.
\]

Stąd orbita fazowa

\[
t\longmapsto \big(f_{p,m}(1/2+it)\big)_{p,m}
\]

jest względnie zwarta w \(\ell^2\): dowolnie mały ogon można odciąć jednolicie względem \(t\), a skończony początek porusza się po skończenie wymiarowym torusie faz.

W eksperymencie do \(10^7\) otrzymano:

| granica \(X\) | pary bliźniacze | częściowa suma Bruna | norma² stanu log-Eulera | energia pochodnej przy \(1/2\) |
|---:|---:|---:|---:|---:|
| \(10^2\) | 8 | 1.330990 | 1.397706 | 7.199475 |
| \(10^4\) | 205 | 1.616894 | 1.683863 | 19.104253 |
| \(10^6\) | 8 169 | 1.710777 | 1.777747 | 31.083360 |
| \(10^7\) | 58 980 | 1.738357 | 1.805327 | 37.220471 |

To wyraźnie pokazuje rozdzielenie dwóch obiektów: łoże stabilizuje się, natomiast kanał pochodnej nadal rośnie.

---

## 3. Pierwsza luka: pochodna nie musi mieszkać w przestrzeni łoża

Pochodna usuwa pamięciowy czynnik \(1/m\):

\[
-\partial_s\frac{p^{-ms}}m
=(\log p)p^{-ms}.
\]

Jej energia wynosi

\[
D_T(\sigma)
=
\sum_{p\in T}
\frac{(\log p)^2}{p^{2\sigma}-1},
\]

gdzie końce par są liczone z odpowiednią krotnością.

Dla \(\sigma>1/2\) klasyczne oszacowania sitowe wystarczają do zbieżności. Na samym brzegu \(\sigma=1/2\) zbieżność Bruna nie rozstrzyga jednak szeregu

\[
\sum_{p\in T}\frac{(\log p)^2}{p-1}.
\]

Numerycznie energia ta rośnie mniej więcej o stałą porcję przy każdym kolejnym rzędzie wielkości. Nie jest to dowód rozbieżności, lecz bardzo jasny sygnał strukturalny:

\[
\boxed{
\text{zwarte łoże należy do }\mathcal H_0,
\quad
\text{jego pochodna jest przepływem brzegowym i może należeć dopiero do }\mathcal H_{-1}.
}
\]

Potrzebna jest więc trójka przestrzeni, a nie jedna:

\[
\mathcal H_1
\subset
\mathcal H_0
\subset
\mathcal H_{-1}.
\]

To dobrze odpowiada intuicji MRK: **pamięć jest stanem łoża, natomiast decyzja/zmiana jest strumieniem przez jego twarz**. Nie należy wymagać, aby oba miały tę samą normę.

---

## 4. Dokładny dwuport \(\xi\): część wspólna i pochodna

Ustawmy

\[
s=\frac12-iz,
\qquad
A(z)=\xi(s).
\]

Ponieważ

\[
A'(z)=-i\xi'(s),
\]

to

\[
B(z)=iA'(z)=\xi'(s).
\]

Definiujemy dwa porty:

\[
E_+=A+B,
\qquad
E_-=A-B.
\]

Otrzymujemy dokładnie:

\[
A=\frac{E_++E_-}{2},
\qquad
B=\frac{E_+-E_-}{2}.
\]

Równanie funkcyjne i rzeczywistość funkcji \(\xi\) dają

\[
E_-(z)=E_+^{\#}(z)=\overline{E_+(\bar z)}.
\]

Nie jest to więc arbitralny kod dwóch bitów. Funkcja \(\xi\) sama posiada parę:

\[
\boxed{
\text{wspólne łoże }\xi
\quad\pm\quad
\text{przepływ }\xi'.
}
\]

Współczynnik odbicia wynosi

\[
\Theta_\xi(z)=\frac{\xi(s)-\xi'(s)}{\xi(s)+\xi'(s)}.
\]

Po transformacji Cayleya:

\[
\frac{1-\Theta_\xi}{1+\Theta_\xi}
=rac{\xi'}{\xi}.
\]

To łączy wprost nowy dwuport z wcześniejszym programem Weil--Herglotz--Schur. Logarytmiczna pochodna nie jest tu dodatkiem: jest impedancją widzianą od strony portu.

### Strumień przez membranę

Najważniejsza nowa równość brzmi:

\[
|E_+|^2-|E_-|^2
=4\operatorname{Re}(A\overline B)
=4|\xi|^2\operatorname{Re}\frac{\xi'}{\xi}.
\]

Równoważnie:

\[
1-|\Theta_\xi|^2
=
\frac{|E_+|^2-|E_-|^2}{|E_+|^2}.
\]

To jest brakująca metryka kierunku:

- \(|E_+|=|E_-|\): bezstratna granica;
- \(|E_-|<|E_+|\): pasywne wnętrze;
- \(|E_-|>|E_+|\): układ aktywny, produkujący amplitudę.

Sama pętla może być zwarta i symetryczna, a jednak należeć do trzeciego przypadku.

---

## 5. Znane kryterium trafia dokładnie w tę konstrukcję

Masatoshi Suzuki definiuje

\[
E(z)=\xi(1/2-iz)+\xi'(1/2-iz),
\qquad
\Theta(z)=E^{\#}(z)/E(z),
\]

i przytacza/wykorzystuje dokładną równoważność:

\[
RH
\iff E\in HB
\iff \Theta\text{ jest meromorficzna i wewnętrzna w }\mathbb C_+.
\]

Dla \(z\in\mathbb R\) bezstratność

\[
|\Theta(z)|=1
\]

jest bezwarunkowa. Hipoteza Riemanna jest dokładnie żądaniem, aby po stronie

\[
\operatorname{Im}z>0
\quad\Longleftrightarrow\quad
\operatorname{Re}s>1/2
\]

nie pojawiły się bieguny ani wzmocnienie oraz aby

\[
|\Theta(z)|<1.
\]

Na siatce obejmującej \(0.137\le \operatorname{Re}z\le60\) otrzymano:

| \(\operatorname{Im}z\) | min \(|\Theta_\xi|\) | max \(|\Theta_\xi|\) | naruszenia \(|\Theta|\le1\) |
|---:|---:|---:|---:|
| 0.00 | 1.000000 | 1.000000 | 0 |
| 0.02 | 0.861742 | 0.998153 | 0 |
| 0.10 | 0.474580 | 0.990800 | 0 |
| 0.50 | 0.066288 | 0.954849 | 0 |
| 1.00 | 0.112579 | 0.911793 | 0 |

To jest tylko diagnostyka skończonej siatki, nie dowód. Jej rola polega na sprawdzeniu, czy kod i znaki zostały dobrane poprawnie.

---

## 6. Dlaczego zwarta pętla i odbicie nie wystarczają

Zbudowano dwa skończenie wymiarowe modele kontrolne. Dla rzeczywistego wielomianu \(A(z)\) zdefiniowano

\[
E_+=A+iA',
\qquad
E_-=A-iA',
\qquad
\Theta_A=E_-/E_+.
\]

### Świat z zerami rzeczywistymi

Dla

\[
A(z)=(z^2-1)(z^2-9)
\]

na całej testowanej górnej półpłaszczyźnie otrzymano

\[
\max|\Theta_A|=0.984743<1.
\]

### Symetryczny świat z zerami poza osią

Dla zer

\[
\pm0.7\pm1.3i
\]

zachowane są:

- skończony wymiar;
- zwartość;
- symetria odbicia;
- moduł jeden na rzeczywistym brzegu.

Mimo to w górnej półpłaszczyźnie:

\[
\max|\Theta_A|=72.317853.
\]

Zatem:

\[
\boxed{
\text{zwartość}+\text{odbicie}+\text{domknięty obieg}
\not\Rightarrow RH.
}
\]

Brakującą własnością jest **pasywność ukierunkowana**, nie kolejna symetria.

---

## 7. Wnętrze między bramami: co daje pochodna

Niech \(c_j=p_j+1\) oznacza środek kolejnej znalezionej pary bliźniaczej i niech

\[
M(x)=\sum_{n\le x}\frac{\Lambda(n)}n.
\]

W komórce \([c_j,c_{j+1}]\) porównano długość logarytmiczną z rzeczywistą masą zdarzeń:

\[
\ell_j=\log\frac{c_{j+1}}{c_j},
\qquad
m_j=M(c_{j+1})-M(c_j),
\]

\[
r_j=\ell_j-m_j.
\]

Definiując uchwyt brzegowy

\[
h(x)=\log x-M(x),
\]

dostajemy dokładnie:

\[
\boxed{r_j=h(c_{j+1})-h(c_j).}
\]

Czyli scalarne echo wnętrza jest dyskretną pochodną uchwytu i teleskopuje między warstwami. Błąd numeryczny tej tożsamości wyniósł

\[
3.57\cdot10^{-15}.
\]

Dla przedziałów do \(10^7\):

\[
\sum|r_j|=2.039361,
\]

natomiast po ważeniu masą Bruna:

\[
\sum b_j|r_j|=0.05484974.
\]

To wspiera obraz, że łoże Bruna może skompresować podpisane echo do operatora śladowego.

### Ale scalar nie pamięta twarzy wnętrza

Dwa różne rozkłady zdarzeń w tej samej komórce mogą mieć identyczne \(m_j\), a więc identyczne \(r_j\), lecz inne transformaty Mellina/Fouriera. Scalarne echo pamięta całkowitą masę, ale nie kolejność i położenie zdarzeń.

Dlatego nie jest jeszcze wiernym readbackiem funkcji \(\xi\). Potrzebny jest co najmniej operator momentów albo pełna odpowiedź brzegowa zależna od parametru spektralnego.

---

## 8. „Kanapka Bruna” działa, ale tylko dla ograniczonego wnętrza

Niech

\[
J_T\in\mathcal S_2
\]

będzie półgęstością Bruna, a \(W(z)\) operatorem odpowiedzi wnętrza. Jeśli

\[
W(z)\in\mathcal B(\mathcal H),
\]

to

\[
K(z)=J_TW(z)J_T
\]

jest klasy śladowej i

\[
\boxed{
\|K(z)\|_1
\le
\|J_T\|_2^2\,\|W(z)\|.
}
\]

To jest dokładny mechanizm, dzięki któremu skończona warstwa bliźniacza może zamknąć nieskończenie bogate, lecz ograniczone echo.

Ograniczoność \(W\) jest jednak istotna. Dla

\[
W=\operatorname{diag}(1/b_j)
\]

otrzymujemy

\[
J_TWJ_T=I.
\]

W granicy nieskończonej identyczność nie jest zwarta. Zatem półgęstość Bruna nie uratuje transformacji, która w środku musi odwracać jej małe wagi przez coraz większe wzmocnienie.

W danych do \(10^7\):

\[
\max_j\frac{m_j}{b_j}=789.35,
\qquad
\max_j\frac{|r_j|}{b_j}=147.62.
\]

To nie dowodzi nieograniczoności operatora docelowego, ale ostrzega, że najprostszy surowy readback nie jest naturalnie ograniczony w metryce Bruna.

---

## 9. Najbardziej naturalna prosta transformata międzybramowa nie jest pasywna

Każdą komórkę przeskalowano logarytmicznie do \([0,1]\). Dodatnią miarę atomową utworzoną przez \(\Lambda(n)/n\) znormalizowano do masy jeden i porównano z jednostajnym łożem.

Dla ich transformat charakterystycznych zdefiniowano naiwny współczynnik:

\[
\Theta_{\rm naive}(\omega)
=
\frac{\phi_{\rm bed}(\omega)-\phi_{\rm echo}(\omega)}
     {\phi_{\rm bed}(\omega)+\phi_{\rm echo}(\omega)}.
\]

Przebadano 5 000 komórek i 100 częstotliwości na komórkę:

- 500 000 próbek;
- 54 328 naruszenia \(|\Theta_{\rm naive}|\le1\);
- udział naruszeń: 10.8656%;
- 99. percentyl: 3.1349;
- maksimum: 649.1648.

Największe wzmocnienie wystąpiło, gdy transformata łoża i transformata echa niemal dokładnie się skasowały w mianowniku.

Wniosek nie brzmi „żadna transformata nie zadziała”. Brzmi:

\[
\boxed{
\text{samo znormalizowanie wnętrza na podobieństwo bramy nie tworzy pasywności.}
}
\]

Pasywność musi wynikać z głębszej dodatniej formy albo konserwatywnego sprzężenia.

---

## 10. Druga luka: skończona masa nie wybiera wyłącznie bliźniaczych

Dla każdego ustalonego niezerowego parzystego przesunięcia \(h\) metody sitowe dają zbieżność sumy odwrotności par pierwszych \((p,p+h)\). Numeryka dla \(h=2,4,6,8,10,12,18,30\) pokazuje takie same jakościowo stabilizujące się warstwy.

Zatem:

\[
\boxed{
\text{zwartość warstwy stałej szczeliny nie wyróżnia sama z siebie }h=2.
}
\]

Bliźniacze pozostają wyjątkowe jako:

- najmniejsza możliwa dodatnia szczelina między nieparzystymi pierwszymi;
- dolna brama koła \(6k\pm1\);
- najniższa skala lokalnego odbicia.

Ale potrzebna jest zasada dziedziczenia pokazująca, dlaczego większe \(h\) są złożonym echem warstwy \(h=2\), a nie równorzędnymi niezależnymi łóżkami.

---

## 11. Trzecia luka: wyczerpanie warstwy

Zbieżność Bruna nie mówi, czy par bliźniaczych jest nieskończenie wiele. Gdyby rzeczywiste kolejne pary miały stanowić jedyne granice komórek aż do nieskończoności, potrzebowalibyśmy dodatkowo hipotezy o nieskończoności bliźniaczych.

Bezpieczniejsza architektura pozostaje taka:

\[
\boxed{
\text{pełna nieskończona obręcz }6k-1\,|\,6k\,|\,6k+1,
}
\]

z kodem

\[
00,\ 01,\ 10,\ 11,
\]

gdzie zdarzenia \(11\) tworzą zwarty aktywny ekran Bruna, a pozostałe stany przenoszą echo i pamięć między ekranami. Wtedy nośnik istnieje bez zakładania nieskończoności par bliźniaczych.

---

## 12. Pozioma i pionowa pętla

Po tej bramce naturalna komórka ma dwie osie.

### Oś pozioma — dwa porty jednej warstwy

\[
E_+=\xi+\xi',
\qquad
E_-=\xi-\xi'.
\]

Opisuje ona wspólność i różnicę, wejście i odbicie.

### Oś pionowa — przejście między skalami

\[
\text{łoże niższe}
\xrightarrow{W(z)}
\text{echo wyższe}
\xrightarrow{J_T}
\text{nowe zwarte łoże}.
\]

Daje to cztery kanały:

| kod transformacyjny | znaczenie |
|---|---|
| 00 | wspólne poziomo i wspólne pionowo — łoże obu osi |
| 01 | wspólne poziomo, różnica między skalami |
| 10 | różnica portów, wspólne między skalami |
| 11 | różnica w obu osiach — sonda/holonomia/narożnik |

To jest inny kod niż kod zajęcia portów \(00/01/10/11\). W kodzie transformacyjnym **00 nie jest pustką**, lecz najgłębszym wspólnym łożem. To wyjaśnia wcześniejszy dyskomfort związany z interpretacją 00 jako biernego braku.

---

## 13. Co dokładnie jeszcze brakowało

### 13.1. Metryka strumienia

Część wspólna i różnica mówią, jakie kanały istnieją. Nie mówią, który kanał jest wejściem, który wyjściem i czy wnętrze wzmacnia sygnał. Potrzebna jest forma strumienia

\[
\mathcal F(z)=|E_+|^2-|E_-|^2.
\]

To ona nadaje odbiciu kierunek i znak.

### 13.2. Przestrzeń brzegowa dla pochodnej

Stan Bruna jest skończony w \(\mathcal H_0\), lecz generator skali może być nieograniczony na brzegu. Potrzebny jest model portowy/usztywniona trójka Hilberta, w której pochodna jest legalnym strumieniem z \(\mathcal H_1\) do \(\mathcal H_{-1}\).

### 13.3. Wierny operator wnętrza

Scalarne echo pamięta masę, ale nie rozmieszczenie zdarzeń. \(W(z)\) musi zachować pełną odpowiedź Mellina, fazę, potęgi rodzin i wkład archimedesowy.

### 13.4. Pasywność

Nie wystarczy, że \(K(z)\) jest zwarty. Trzeba udowodnić

\[
|\Theta_K(z)|\le1
\quad
(\operatorname{Im}z>0),
\]

bez zakładania RH i bez użycia zer jako wyroczni.

### 13.5. Minimalność i brak ciemnego sektora

Ukryty tryb może być całkowicie niewidoczny na brzegu, a mimo to nieść własną orbitę poza osią. Realizacja musi być jednocześnie sterowalna i obserwowalna. W języku MRK: każda wewnętrzna genealogia musi zostawić ślad na którejś z czterech twarzy komórki.

To prawdopodobnie jest najgłębsza brakująca rzecz. **Pamięć nie może być tylko skończona; musi być wiernie widzialna w odbiciu.**

---

## 14. Właściwy cel następnej bramki

Następna bramka nie powinna szukać kolejnej luźnej transformaty. Powinna próbować skonstruować minimalny pasywny układ portowy:

\[
\boxed{
\texttt{MRK\_RH\_BRUN\_DE\_BRANGES\_MINIMAL\_PASSIVE\_COLLIGATION\_v0.31C}
}
\]

z operatorem

\[
K(z)=J_TW(z)J_T
\]

i następującymi wymaganiami:

1. \(W(z)\) jest analityczny i ograniczony w odpowiedniej metryce grafowej;
2. pełna funkcja charakterystyczna układu jest dokładnie
   \[
   \Theta_K(z)=\frac{\xi-\xi'}{\xi+\xi'};
   \]
3. domknięcie na brzegu jest \(J\)-unitarne;
4. wnętrze jest Schurowsko kontrakcyjne;
5. realizacja jest minimalna, więc nie ma niewidocznego sektora;
6. readback prime-side zawiera razem liczby pierwsze, potęgi i człon archimedesowy;
7. cztery kanały poziome/pionowe przeplatają się z rzeczywistym operatorem Sonina--Weila.

Jeżeli uda się skonstruować taki układ bez założenia RH, wtedy znane kryterium funkcji wewnętrznej zamknie dowód automatycznie. Problem został więc sprowadzony do bardzo konkretnego pytania konstrukcyjnego:

\[
\boxed{
\text{czy arytmetyczne wnętrze ma pasywną, minimalną i wierną realizację o ekranie Bruna?}
}
\]

---

## 15. Status bramki

```text
PASS  warstwa odwrotności bliźniaczych daje dodatni operator klasy śladowej
PASS  logarytmiczny stan Eulerowski bliźniaczych należy do l2 na osi 1/2
PASS  jego orbita fazowa jest względnie zwarta
PASS  ξ+ξ′ i ξ−ξ′ tworzą dokładny dwuport common/difference
PASS  transformacja Cayleya portu daje dokładnie ξ′/ξ
PASS  znane kryterium utożsamia RH z wewnętrznością tego odbicia
PASS  scalarne echo między bramami jest dokładną pochodną uchwytu brzegowego
PASS  ograniczona kanapka Bruna jest klasy śladowej

NO-GO  Brun sam nie kontroluje generatora pochodnej na brzegu 1/2
NO-GO  zwartość i symetria odbicia nie implikują RH
NO-GO  skończona masa warstwy nie wyróżnia wyłącznie szczeliny h=2
NO-GO  najprostsza normalizacja komórek międzybramowych nie jest pasywna
NO-GO  dowolna odpowiedź wnętrza nie musi być ograniczona w metryce Bruna
NO-GO  scalarna masa wnętrza nie jest wiernym readbackiem jego fazy i kolejności

OPEN  zbudowanie prime+completion operatora W(z)
OPEN  właściwa przestrzeń brzegowa dla nieograniczonego generatora skali
OPEN  pasywna minimalna koligacja bez ciemnego sektora
OPEN  wyczerpanie bez zakładania nieskończoności bliźniaczych
OPEN  dokładny czterokanałowy intertwiner Brun ↔ Sonin ↔ Weil

RH_PROVED = false
```

## Konkluzja

Intuicja o skończonej aktualnej warstwie była wartościowa. Brun daje realny mechanizm zwartości, a nie tylko symbol. Jeszcze ważniejsze okazało się jednak odkrycie, że funkcja \(\xi\) sama ma dokładną strukturę „łoże ± pochodna”.

Brakującym elementem nie jest prawdopodobnie kolejna liczba ani kolejny bit. Jest nim **ukierunkowana forma przepływu**, która rozróżnia:

\[
\text{zamknięcie pasywne}

e
\text{zamknięcie ze wzmacniaczem ukrytym w środku}.
\]

Dopiero połączenie:

\[
\boxed{
\text{zwartość Bruna}
+
\text{pochodna jako port}
+
\text{pasywność}
+
\text{minimalność genealogii}
}
\]

ma szansę wyeliminować wolną orbitę \(1/2\pm a\).
