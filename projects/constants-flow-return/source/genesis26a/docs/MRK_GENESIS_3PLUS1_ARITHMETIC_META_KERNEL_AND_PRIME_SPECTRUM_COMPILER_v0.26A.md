# MRK_GENESIS_3PLUS1_ARITHMETIC_META_KERNEL_AND_PRIME_SPECTRUM_COMPILER_v0.26A

## Status zamrożenia

```text
32 / 32 bramki obowiązkowe: PASS
19 / 19 testów automatycznych: PASS
audyt literalnych π/e/φ w generatorze: PASS
odziedziczone pakiety v0.25A–F: SHA-256 zapisane
RH: NIEUDOWODNIONE
pełna aktualna fizyka: NIESKOMPILOWANA
status fizyczny: KINEMATIC_SEEDS_ONLY
```

## Wynik główny

Znaleziono małe jądro `3+1`, w którym trzy znane stałe nie są wejściowymi liczbami, lecz niezmiennikami trzech najprostszych relacji:

\[
\boxed{
1
+
\text{przepływ}
+
\text{domknięcie}
+
\text{pamięć projektowa}
}
\]

co daje:

\[
\boxed{
1,
\quad e_{\rm rel},
\quad \pi_{\rm rel},
\quad \varphi_{\rm rel}
}
\]

Nie są one traktowane jako magiczny alfabet. Każda ma oddzielną genezę i drugiego świadka:

| Niezmiennik | Minimalna relacja | Wynik generatora | Drugi świadek |
|---|---|---:|---|
| `1` | tożsamość | `1` | dokładny |
| przepływ `e` | coraz drobniejsze samoskładanie | `2.718279110260366` | szereg silni `2.7182818284590455` |
| domknięcie `π` | pierwszy powrót minimalnej orientacji | `3.141592653589794` | Wallis `3.1415926531972147` |
| pamięć `φ` | najmniejsza prymitywna pamięć binarna | `1.618033988749895` | iloraz Fibonacciego `1.618033988749894` |

W generatorze nie ma `math.pi`, `math.e`, `numpy.pi` ani dziesiętnych przybliżeń tych trzech wartości.

---

# 1. Dlaczego powstała nowa gałąź

`v0.25A–F` dało bardzo dobry runtime:

- czworokątne twarze;
- cztery porty;
- dwie osie;
- strukturalny i kolejnościowy kod;
- fold/unfold;
- część wspólną i różnicową;
- drugi świadek;
- residual twarzy i szwu;
- nieabelową pamięć;
- przepływ struktury;
- rzadką pamięć aktywnego frontu.

Problem polegał na tym, że kolejne prawa zaczynały być wpisywane jako następne kompilatory warstw. Brakowało jednego meta-jądra, które generuje sam język warstwy.

`v0.26A` zmienia pytanie z:

```text
jak zbudować następną warstwę?
```

na:

```text
jakie minimalne relacje muszą istnieć,
aby warstwa sama skompilowała strukturę,
kolejność, spektrum, fold i residual?
```

---

# 2. Co zachowano z wcześniejszego „Genesis”

Audyt historii wykazał dwa różne użycia słowa Genesis.

`WATER GENESIS STACK` był ważnym stosowym kompilatorem gotowych warstw, ale nie minimalnym początkiem. Natomiast późniejsza komórka Genesis miała właściwy warunek:

\[
\text{zewnętrznie }I,
\qquad
\text{wewnętrznie niezerowa pamięć}.
\]

W `v0.26A` minimalny operator orientacji ma:

\[
J^4=I,
\]

ale po drodze odwiedza cztery różne stany. Certyfikat uzyskał:

```text
external return error = 0
internal distinct states = 4
winding nonzero = True
```

To jest pierwsza zamrożona definicja Genesis tej gałęzi.

Szczegółowy audyt znajduje się w:

[LINEAGE_AUDIT_GENESIS_PI_E_PHI.md](LINEAGE_AUDIT_GENESIS_PI_E_PHI.md)

---

# 3. Dlaczego `3+1` jest naturalne

Te trzy niezmienniki odpowiadają trzem różnym pytaniom.

## 3.1. Jak relacja trwa? — `e`

Jeżeli jeden przyrost dzielimy na `n` części i każdą część składamy z dotychczasowym stanem:

\[
\left(1+\frac1n\right)^n,
\]

to granica nie zależy od konkretnego podziału, lecz od prawa ciągłej kompozycji.

`e` jest więc odczytem **przepływu**.

## 3.2. Jak relacja wraca? — `π`

Jeżeli minimalny operator orientacji tworzy dwie osie i po pełnym cyklu wraca do tożsamości, jego pierwszy okres definiuje domknięcie.

`π` jest odczytem **połowy pełnego powrotu**.

## 3.3. Jak relacja pamięta poprzedni krok? — `φ`

Najmniejsza dwuetapowa pamięć, która miesza dwa stany i jest nieodwracalna projektowo w kierunku dominującym, stabilizuje stosunek kolejnych warstw.

`φ` jest odczytem **pamięci projektowej**.

## 3.4. Co je łączy? — `1`

`1` jest wspólną tożsamością, względem której:

- przepływ mierzy przyrost;
- cykl mierzy powrót;
- pamięć mierzy zmianę proporcji.

Najkrócej:

\[
\boxed{
1=\text{tożsamość},
\quad e=\text{kompozycja},
\quad \pi=\text{domknięcie},
\quad \varphi=\text{pamięć}.
}
\]

To nie jest twierdzenie, że tylko te trzy stałe istnieją. Jest to wynik minimalnego języka tej bramki.

---

# 4. Dzisiejsza komórka MRK została skompilowana

Najmocniejszym wynikiem `v0.26A` nie jest samo odzyskanie wartości stałych. Jest nim to, że z tego samego małego jądra można odtworzyć lokalną mikroarchitekturę `v0.25`.

## 4.1. Cztery porty z jednej orbity

Minimalny operator:

\[
J=
\begin{pmatrix}
0&-1\\
1&0
\end{pmatrix}
\]

daje:

\[
u,
\quad Ju,
\quad -u,
\quad -Ju.
\]

Czyli:

```text
          Ju
           ↑
           │
 -u  ←──── F ────→ u
           │
           ↓
         -Ju
```

Cztery kierunki nie zostały wpisane. Są orbitą jednego kierunku i jednego operatora.

## 4.2. Czworo dzieci z dwóch różnic binarnych

Dwie niezależne relacje `C₂` dają:

\[
C_2\times C_2
\]

i dokładnie cztery dzieci. Radix `4` staje się wynikiem, nie parametrem.

## 4.3. Wspólność i trzy różnice

Charaktery `C₂×C₂` generują ortogonalną macierz Hadamarda. Otrzymujemy:

- jeden mod wspólny;
- dwie różnice osiowe;
- jedną różnicę mieszaną.

To jest dokładnie algebra v0.25B, ale teraz skompilowana z dualności skończonej grupy.

## 4.4. Hilbert jako klasa, nie wpisana krzywa

Enumeracja wszystkich dróg przez cztery dzieci z wymogiem sąsiedztwa krawędziowego daje osiem skierowanych legalnych motywów. Klasyczny wzór Hilberta jest jednym z nich wraz z obrotami i odbiciami.

Wniosek:

> lokalny motyw nie musi być zapisany jako obraz; może zostać wygenerowany z kontraktu przejścia.

## 4.5. Skala zmienia kwant kolejności

Dla radiksu `4` naiwny diagram daje residual:

\[
4-1=3.
\]

Dopiero gdy następnik wyższej warstwy przesuwa o cały blok dzieci, zachodzi komutacja fold–order.

To wyjaśnia, dlaczego kolejność i struktura są uzupełniające, lecz nie można używać tego samego kroku na każdej skali.

---

# 5. Teoria liczb jako kod samo-kompilacji

## 5.1. Kolejność

Następnik generuje liczby naturalne.

## 5.2. Struktura

Nieredukowalne elementy mnożenia generują liczby pierwsze. Nie podano listy pierwszych. Program odzyskał dokładnie 25 liczb pierwszych do 100.

Każda liczba ma kod:

\[
\mathbf v(n)=(v_2(n),v_3(n),v_5(n),\ldots).
\]

Dla `1≤n≤500` rekonstrukcja była dokładna dla wszystkich przypadków.

## 5.3. Spektrum

Logarytm skompilowany jako jedyny ciągły homomorfizm mnożenia do dodawania daje fazowe charaktery:

\[
\chi_t(n)=e^{-it\log n}.
\]

Maksymalny błąd multiplikatywności w teście wyniósł:

\[
1.89\cdot10^{-14}.
\]

Mamy więc trzy odczyty jednego świata:

\[
\boxed{
\text{struktura }\mathbf v(n)
\quad+
\text{kolejność }n\mapsto n+1
\quad+
\text{spektrum }\chi_t(n).
}
\]

Ważna korekta: kolejność i struktura są komplementarnymi kodami, ale formalnym dualem struktury multiplikatywnej jest przestrzeń charakterów.

---

# 6. Produkt Eulera jako fold

Dla sześciu wygenerowanych pierwszych do 13 i czterech windingów każdej osi otrzymaliśmy `4096` unikalnych adresów.

Lokalny iloczyn i globalna suma różniły się o:

\[
8.88\cdot10^{-15}.
\]

To daje dokładny, skończony kontrakt:

```text
lokalne generatory pierwsze
↔ wszystkie globalne liczby z ich windingów
```

oraz mocny obraz MRK:

- `prime` — komórka prymitywna;
- `prime power` — kolejne windingi;
- liczba złożona — jednoczesny adres wielu generatorów;
- produkt Eulera — fold lokalnych pamięci;
- suma Dirichleta — readback globalnej kolejności struktur.

Nie oznacza to, że pojedyncza liczba pierwsza odpowiada pojedynczemu zeru.

---

# 7. RH: co naprawdę zostało przybliżone

## 7.1. Archimedesowe lustro

Z wygenerowanego parametru domknięcia utworzono funkcję theta. Odbicie:

\[
\theta(t)=t^{-1/2}\theta(1/t)
\]

przeszło z residualem:

\[
4.44\cdot10^{-16}.
\]

Kontrole z parametrem niższym o 10%, wyższym o 10%, liczbą `3` i niezmiennikiem projektowym dawały residuale od `1.12·10⁻²` do `1.48·10⁻¹`.

To jest pierwszy twardy most:

\[
\boxed{
\text{minimalne domknięcie relacyjne}
\to
\text{prawidłowe odbicie theta}.
}
\]

## 7.2. Czego to nie daje

Nie daje:

- analitycznego przedłużenia zety w nowym formalizmie;
- formuły jawnej jako twierdzenia meta-jądra;
- samosprzężonego operatora o pełnym widmie zer;
- dodatniości Weila;
- RH.

## 7.3. Właściwy kontrakt prime–zero

Następna gałąź nie powinna dopasowywać:

\[
p_n\leftrightarrow\rho_n.
\]

Powinna odtwarzać kontrakt rozkładowy:

\[
\text{strona prime powers}
=
\text{strona spektralna}
+
\text{archimedesowe składniki}.
\]

Dopiero dodatniość i kompletność mogą rozstrzygać RH.

---

# 8. Czy z tego może skompilować się fizyka?

## 8.1. Co już wynika

Z jądra wynikają kinematyczne cegły:

1. **ciągły przepływ** — prawo wykładniczej kompozycji;
2. **faza i domknięcie** — jedna struktura zespolona;
3. **cztery porty i twarz** — minimalna lokalna komórka;
4. **część wspólna/różnicowa** — transformata charakterów;
5. **holonomia** — residual dwóch dróg;
6. **kwaternionowy szkielet** — druga antykomutująca struktura zespolona;
7. **lokalny/globalny fold** — produkt Eulera i Poisson jako arytmetyczne wzorce.

## 8.2. Co może pojawić się warunkowo

Jeżeli trwałe residuale na kolejnej warstwie tworzą domkniętą algebrę reprezentacji, można zwiększyć rangę opisu. Matematycznie naturalniejsza droga arytmetyczna prowadzi najpierw przez `GL(n)` i funkcje `L`; `SU(n)` jest możliwym sektorem unitarnym po dodatkowych warunkach.

`n` nie może być numerem warstwy. Musi wynikać z minimalnego wymiaru reprezentacji potrzebnego do domknięcia danych.

## 8.3. Co nadal jest otwarte

Nie mamy jeszcze kompilatora:

- metryki;
- sygnatury czasoprzestrzeni;
- zasady działania;
- lokalnej prędkości propagacji;
- stałych sprzężeń;
- mas i ładunków;
- pełnych równań Maxwella;
- Yang–Millsa;
- Modelu Standardowego;
- grawitacji.

Dlatego najuczciwszy status to:

\[
\boxed{
\text{zalążek kompilatora kinematyki, nie skompilowana fizyka}.
}
\]

---

# 9. Jak działa samokompilacja warstw

Deskryptor warstwy podaje tylko:

```text
aktywne generatory
reprezentację
rozdzielczość
regułę kolejności
funkcję testową / świadka
```

Meta-jądro generuje:

```text
strukturę
kolejność
spektrum
fold/unfold
residual
```

Jeżeli residual:

- zanika — wzór jest wystarczający;
- składa się w rodzica — następuje promocja skali;
- wymaga dzieci — następuje refine;
- należy do pętli — zostaje pamięcią relacji;
- powraca w wielu kontekstach i domyka nową algebrę — rodzi się bogatszy język warstwy;
- nie ma niezależnego świadka — `PROBE`.

To łączy `v0.25F` z teorią liczb:

> zablokowany przepływ struktury może oznaczać nie przeszkodę w świecie, lecz niewystarczający język reprezentacji. Nowy generator jest legalny dopiero wtedy, gdy usuwa residual na holdoucie i zachowuje wszystkie wcześniejsze foldy.

---

# 10. Zamrożone prawa v0.26A

1. Nie wolno wpisywać wartości `π`, `e`, `φ` do generatora.
2. Każdy zamrażany niezmiennik wymaga niezależnego świadka.
3. Genesis wymaga zewnętrznego powrotu i niezerowej pamięci wewnętrznej.
4. `e` jest niezmiennikiem ciągłej kompozycji lokalnych przyrostów.
5. `π` jest połową pierwszego powrotu minimalnej orientacji tworzącej dwie osie.
6. `φ` jest dominującym niezmiennikiem minimalnej prymitywnej pamięci binarnej, nie uniwersalnym prawem skali.
7. Cztery porty są orbitą jednego kierunku.
8. Czworo dzieci wynika z `C₂×C₂`.
9. Baza common/difference wynika z charakterów tej grupy.
10. Lokalna klasa Hilberta jest enumerowana z warunku sąsiedztwa, nie wklejana jako obraz.
11. Kwant kolejności musi skalować się razem ze strukturą.
12. Pierwsze są generowane jako nieredukowalne, nie dostarczane w tabeli.
13. Wektory wycen pierwszych są kodem struktury.
14. Następnik jest kodem kolejności.
15. Charaktery multiplikatywne są kodem spektralnym.
16. Produkt Eulera jest lokalno-globalnym foldem.
17. Potęgi pierwszych są windingami prymitywnych generatorów.
18. Odbicie theta jest obowiązkową kontrolą archimedesową.
19. Nie wolno utożsamiać pojedynczych pierwszych z pojedynczymi zerami.
20. Równanie funkcyjne nie jest dowodem RH.
21. Numer warstwy nie wyznacza `SU(n)`.
22. `SU(2)` jest na tym etapie szkieletem reprezentacyjnym, nie potwierdzoną fizyką.
23. Maxwell i Model Standardowy nie są wpisywane ani ogłaszane jako wyprowadzone.
24. Warstwa ma być deskryptorem, nie klasą z gotowymi prawami.

---

# 11. Wyniki i kontrole

Pełna tabela:

[gate_results.csv](../results/gate_results.csv)

Najważniejsze:

```text
source hardcoding audit                 PASS
three independent constant witnesses    PASS
Genesis return-with-memory              PASS
four-port cell compilation              PASS
C2xC2 common/difference basis           PASS
scale/order interchange                 PASS
prime derivation                        PASS
finite Euler fold                       PASS
Möbius incidence inversion              PASS
theta mirror + wrong-mirror controls    PASS
quaternionic kinematic skeleton         PASS
RH proof                                NOT CLAIMED
current physics derivation              NOT CLAIMED
```

---

# 12. Najważniejszy werdykt

Najpiękniejsza wersja dzisiejszego modelu nie zaczyna od π, e, φ, liczb pierwszych, Hilberta ani `SU(2)`.

Zaczyna od:

\[
\boxed{
\text{tożsamości}
+
\text{kompozycji}
+
\text{powrotu}
+
\text{minimalnej pamięci}
+
\text{drugiego świadka}.
}
\]

Z tego wychodzą:

```text
przepływ        → e
orientacja      → π
pamięć          → φ
dwie osie       → 4 porty
dwie różnice    → 4 dzieci
charaktery      → common/difference
następnik       → kolejność
mnożenie        → struktura pierwszych
Mellin/Fourier  → odbicie spektralne
Euler/Poisson   → lokalno-globalny fold
```

To jest znacznie mocniejszy zalążek niż wcześniejsze ręczne kompilatory warstw.

Jednocześnie wynik zatrzymuje się w uczciwym miejscu:

> Meta-jądro potrafi skompilować arytmetyczną strukturę, lokalną komórkę i kinematyczne formy przepływu. Nie potrafi jeszcze wybrać jedynego działania i parametrów, które tworzą naszą fizykę.

---

# 13. Następna bramka

Naturalny następny krok to nie nowa warstwa fizyczna, lecz:

```text
MRK_EXPLICIT_FORMULA_TRACE_COMPILER
AND_BLIND_PRIME_SPECTRUM_HOLDOUT_v0.26B
```

Powinna:

1. zamrozić funkcje testowe przed odczytem zer;
2. wygenerować stronę prime-power wyłącznie z nieredukowalnych;
3. odtworzyć archimedesowy składnik z jądra;
4. porównać z niezależnym spektrum zer;
5. użyć złych wag, błędnego lustra i przemieszanych `log p` jako kontroli;
6. nie dopasowywać zer punkt po punkcie;
7. zmierzyć residual przepływu struktury pomiędzy stroną cykli i stroną spektralną;
8. pozostawić dodatniość i kompletność jako jawne, osobne bramki.

Dopiero po tym warto pytać, jaki operator dynamiczny jest rzeczywiście kompilowany przez arytmetykę.
