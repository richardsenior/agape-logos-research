# Model formalny v0.26A — Genesis 3+1 i arytmetyczny meta-kompilator

## 1. Minimalny język

Meta-jądro nie zawiera gotowej listy stałych ani równań fizycznych. Przyjmuje tylko:

\[
\mathfrak K_0=(I,\circ,^{-1},S,\mathsf{Obs},\mathsf{Fold}),
\]

gdzie:

- `I` — relacja neutralna;
- `∘` — kompozycja;
- `^{-1}` — odwrócenie tam, gdzie relacja jest odwracalna;
- `S` — następnik/iteracja;
- `Obs` — porównanie dwóch odczytów;
- `Fold` — przejście od rodziny lokalnych relacji do jednego kodu wyższej warstwy.

Dodatkowo obowiązują dwa metakryteria:

1. **minimalność** — wybieramy najkrótszy obiekt spełniający zadany kontrakt;
2. **drugi świadek** — niezmiennik nie jest zamrażany na podstawie jednej reprezentacji.

## 2. Genesis

Dla ścieżki lub cyklu `H` warunek narodzin komórki wynosi:

\[
\pi(H)=I,
\qquad
\operatorname{Mem}(H)\neq0.
\]

Pierwsze równanie oznacza zewnętrzne domknięcie. Drugie oznacza, że wewnętrzna kolejność nie została wymazana.

W realizacji obrotowej:

\[
J^4=I,
\qquad
\{u,Ju,J^2u,J^3u\}
\]

zawiera cztery różne stany. To jest najprostszy certyfikat Genesis użyty w bramce.

## 3. Rdzeń 3+1

### 3.1. `1` — tożsamość

`1` nie jest kolejną stałą dynamiki. Jest warunkiem możliwości kompozycji:

\[
1\circ x=x\circ1=x.
\]

### 3.2. `e` — niezmiennik przepływu

Minimalne prawo drobnego samoskładania:

\[
G_n(x)=\left(1+\frac{x}{n}\right)^n
\]

prowadzi dla `x=1` do granicy przepływu. Niezależny zapis tej samej relacji powstaje przez liczenie uporządkowanych wielokrotnych kompozycji:

\[
\sum_{k\ge0}\frac1{k!}.
\]

W meta-jądrze `e` oznacza zatem:

\[
\boxed{\text{ciągłą kompozycję lokalnego przyrostu}}.
\]

### 3.3. `π` — niezmiennik domknięcia orientacji

Najmniejszy operator zachowujący normę i orientację, który tworzy dwie osie i nie wraca po dwóch krokach, spełnia:

\[
J^2=-I.
\]

Ciągły przepływ:

\[
U(t)=\exp(tJ)
\]

ma pierwszy dodatni okres `T`. Wtedy:

\[
\pi_{\rm rel}=\frac T2.
\]

W meta-jądrze `π` oznacza:

\[
\boxed{\text{połowę minimalnego pełnego powrotu orientacji}}.
\]

### 3.4. `φ` — niezmiennik pamięci projektowej

Najmniejsza prymitywna binarna pamięć dwustanowa ma operator:

\[
F=\begin{pmatrix}0&1\\1&1\end{pmatrix}.
\]

Po wielokrotnym zastosowaniu kierunek projektu stabilizuje się w dominującej przestrzeni własnej. Jej wartość własna jest niezmiennikiem skali pamięci.

W meta-jądrze `φ` oznacza:

\[
\boxed{\text{projektowy stały stosunek minimalnej pamięci drugiego rzędu}}.
\]

Nie oznacza to automatycznie fizycznego prawa skalowania każdej warstwy.

## 4. Kompilacja komórki v0.25

### 4.1. Cztery porty

Z jednego kierunku i operatora `J` otrzymujemy:

\[
P(u)=\{u,Ju,-u,-Ju\}.
\]

Cztery porty nie są czterema wpisanymi etykietami. Są orbitą jednego kierunku.

### 4.2. Dwie osie

\[
\{u,-u\},
\qquad
\{Ju,-Ju\}.
\]

To daje lokalną ramę pierwotną i dualną.

### 4.3. Czworo dzieci

Dwie niezależne relacje binarne tworzą:

\[
C_2\times C_2
=\{(0,0),(0,1),(1,0),(1,1)\}.
\]

Stąd radix `4` nie jest wpisany osobno. Jest liczbą kombinacji dwóch rozróżnień.

### 4.4. Część wspólna i różnicowa

Charaktery grupy `C₂×C₂` dają tabelę Hadamarda:

\[
H_{\chi,g}=\frac12(-1)^{\langle\chi,g\rangle}.
\]

Pierwszy wiersz jest częścią wspólną, trzy pozostałe są niezależnymi różnicami. Zatem baza z v0.25B jest transformatą harmoniczną minimalnej grupy dzieci.

### 4.5. Lokalna klasa Hilberta

Po wymaganiu:

- odwiedzenia wszystkich czterech dzieci;
- ruchu tylko przez wspólną krawędź;
- braku powtórzeń;

pozostaje osiem skierowanych lokalnych motywów. Hilbert nie jest wpisany jako jeden wyjątkowy obraz; wyłania się klasa legalnych przejść typu U. Globalna gramatyka nadal musi wybierać orientacje tak, aby fold był ciągły między rodzicami.

## 5. Struktura i kolejność

Niech:

\[
S_q(n)=qn
\]

będzie podniesieniem adresu do radiksu `q`, a:

\[
O_1(n)=n+1
\]

lokalnym następnikiem.

Naiwnie:

\[
S_qO_1(n)=qn+q,
\]

\[
O_1S_q(n)=qn+1.
\]

Residual wynosi:

\[
q-1.
\]

Prawidłowy następnik warstwy wyższej to:

\[
O_q(m)=m+q,
\]

i wtedy:

\[
S_qO_1=O_qS_q.
\]

To daje formalny sens zdaniu:

> ten sam proces po foldzie staje się większym kwantem kolejności.

## 6. Kompilator arytmetyczny

### 6.1. Kolejność

Z `1` i następnika powstaje:

\[
1,2,3,\ldots
\]

### 6.2. Struktura

Mnożenie kompilowane przez powtarzane dodawanie tworzy monoid. Jego nieredukowalne generatory to liczby pierwsze.

Dla każdego `n`:

\[
n=\prod_p p^{v_p(n)}.
\]

Wektor:

\[
\mathbf v(n)=(v_2(n),v_3(n),v_5(n),\ldots)
\]

jest kodem struktury.

### 6.3. Odbicie spektralne

Homomorfizm multiplikatywno-addytywny daje skalę:

\[
\ell(ab)=\ell(a)+\ell(b).
\]

Jego fazowe charaktery mają postać:

\[
\chi_t(n)=\exp(-it\ell(n)).
\]

W bramce `log` i `exp` są liczone z lokalnych szeregów, nie z gotowej stałej Eulera.

### 6.4. Fold Eulera

Dla skończonego zbioru wygenerowanych pierwszych `P` i ograniczenia windingu `K`:

\[
\prod_{p\in P}\sum_{j=0}^{K}p^{-js}
=
\sum_{(j_p)\in\{0,\dots,K\}^{P}}
\left(\prod_{p\in P}p^{j_p}\right)^{-s}.
\]

Lewa strona składa lokalne generatory. Prawa strona czyta wszystkie globalne adresy. Test dla sześciu pierwszych i `4^6=4096` adresów dał błąd `8.88·10⁻¹⁵`.

### 6.5. Pamięć Möbiusa

Funkcja Möbiusa jest odwrotnością stałej funkcji `1` w algebrze splotu dzielnikowego:

\[
\sum_{d\mid n}\mu(d)=\delta_{n1}.
\]

Nie trzeba jej wpisywać jako osobnej tablicy. Jest kompilowana z incydencji porządku podzielności.

### 6.6. Prymitywne cykle i windingi

Liczba pierwsza `p` jest nieredukowalnym generatorem, a:

\[
p,p^2,p^3,\ldots
\]

są jego windingami. Strumień von Mangoldta waży każde powtórzenie tą samą pierwotną długością `log p`.

## 7. Odbicie theta i próg RH

Z wygenerowanego niezmiennika domknięcia budujemy:

\[
\theta(t)=\sum_{n\in\mathbb Z}
\exp(-\pi_{\rm rel}n^2t).
\]

Sprawdzany kontrakt:

\[
\theta(t)=t^{-1/2}\theta(1/t).
\]

Maksymalny znormalizowany residual dla wygenerowanego parametru wyniósł:

\[
4.44\cdot10^{-16}.
\]

Najlepsza błędna kontrola miała residual:

\[
1.12\cdot10^{-2}.
\]

To pokazuje, że archimedesowe odbicie wybiera właściwy niezmiennik domknięcia. Nie dowodzi RH.

Do RH nadal brakuje:

1. pełnej formuły śladu/explicit formula w zamrożonym jądrze;
2. kompletności spektrum;
3. dodatniości odpowiedniego funkcjonału;
4. dowodu, że żadne mody poza osią krytyczną nie są legalne.

## 8. Kinematyczne zalążki fizyki

### 8.1. Ciągła dynamika

Prawo kompozycji:

\[
U(t+s)=U(t)U(s)
\]

prowadzi do generatora przepływu i postaci wykładniczej. To jest kinematyka semigrupy/grupy, nie konkretny Hamiltonian.

### 8.2. Faza i `U(1)`

Jedna struktura `J²=-I` daje lokalny sektor fazowy. Transport fazy po krawędziach i iloczyn wokół twarzy dają holonomię/plaquette. To jest kinematyczny szkielet teorii cechowania.

### 8.3. Druga antykomutująca struktura

W czterech wymiarach rzeczywistych przeszukanie macierzy signed-permutation znajduje `A,B` takie, że:

\[
A^2=B^2=-I,
\qquad
AB=-BA.
\]

Wtedy `A,B,AB` tworzą szkielet kwaternionowy. Dopiero po wyborze normy i reprezentacji jednostkowej można mówić o relacji z `SU(2)`.

### 8.4. Czego nie skompilowano

Nie wyprowadzono:

- sygnatury Lorentza;
- liczby wymiarów czasoprzestrzeni;
- działania Maxwella lub Yang–Millsa;
- grupy Modelu Standardowego;
- mas, ładunków i sprzężeń;
- stałych wymiarowych;
- mechanizmu Bornowskiego ani konkretnego Hamiltonianu.

## 9. Deskryptor warstwy

Warstwa nie powinna już zawierać gotowych równań. Deskryptor ma postać:

\[
D_k=(G_k,R_k,W_k,\Omega_k,\Lambda_k),
\]

gdzie:

- `G_k` — aktywne generatory;
- `R_k` — reprezentacja/ramy;
- `W_k` — witness i funkcja testowa;
- `Ω_k` — reguła kolejności;
- `Λ_k` — rozdzielczość.

Meta-kompilator generuje:

\[
\operatorname{Compile}(D_k)
=
(\text{structure},\text{order},\text{spectrum},\text{fold},\text{residual}).
\]

Jeżeli residual jest trwały, niezależny i domknięty algebraicznie, deskryptor może zostać rozszerzony. Nie wolno utożsamiać numeru warstwy z `n` w `SU(n)`.
