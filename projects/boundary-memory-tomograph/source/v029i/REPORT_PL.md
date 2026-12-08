# MRK BOUNDARY-ONLY ACTIVE MEMORY TOMOGRAPH v0.29I

## Tomografia minimalnej pamięci i genealogii wyłącznie z odpowiedzi brzegowych

## 0. Werdykt

```text
PASS_BOUNDARY_ONLY_MEMORY_ORDER_28_OF_28
PASS_MULTISCALE_MEMORY_PROFILE_28_OF_28
PASS_ENDPOINT_GROUP_CLASSIFICATION_7_OF_7
PASS_MINIMAL_INTERVENTION_SETS_7_OF_7
PASS_IDENTITY_AWARE_PROBE_DESIGN_GLOBAL_OPTIMUM
PASS_COMMON_DIFFERENCE_MEMORY_AS_INDEPENDENT_REQUIREMENT
PASS_OBSERVATIONAL_EQUIVALENCE_AS_VALID_OUTPUT

NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_FINAL_DYNAMICS_AS_FULL_HISTORY
NO_GO_COMMON_ONLY_IDENTITY
NO_GO_DIFFERENCE_ONLY_IDENTITY
NO_GO_UNIQUE_PRIVATE_BH_RECOVERY

OPEN_ONLINE_BUDGETED_ACTIVE_TOMOGRAPH
OPEN_UNKNOWN_FAMILY_AND_PORT_DISCOVERY
OPEN_NONLINEAR_NONSTATIONARY_MEMORY
OPEN_REAL_PHYSICAL_DATA
RH_PROVED = false
```

Bramka usunęła zasadnicze ułatwienie wersji v0.29H. Tam tomograf otrzymywał jawne operatorowe składniki ukrytego splotu. Tutaj zamrożony ewaluator nie dostał macierzy \(B\), \(H\), \(R\), liczby ukrytych modów, chwil ich wejścia do pamięci ani prywatnych nazw gałęzi.

Otrzymał tylko to, co mógłby otrzymać obserwator stojący na membranie układu:

- cztery publiczne porty tworzące dwie rodziny;
- możliwość wysłania wybranej sondy;
- odpowiedź impulsową na kolejnych skalach;
- odpowiedź zerowej częstotliwości, nazwaną końcowym błyskiem;
- sześć dopuszczalnych interwencji brzegowo-kontekstowych.

Na tej podstawie musiał:

1. sam wybrać sondy;
2. odtworzyć minimalną pamięć;
3. znaleźć światy mające ten sam końcowy błysk;
4. ustalić, które rozdziela dynamika, które historia skali, a które dopiero interwencja;
5. wskazać wszystkie minimalne zestawy interwencji;
6. odmówić rozdzielenia genealogii, które są rzeczywiście równoważne dla całego publicznego interfejsu.

W ślepym wyniku wszystkie cele zostały rozpoznane dokładnie.

---

# 1. Co oznacza ukrycie macierzy \(B\) i \(H\)

Prywatne wnętrze syntetycznego świata można zapisać jako stabilny układ dyskretny:

\[
h_{k+1}=R_sh_k+B_s^\top u_k,
\]

\[
y_k=D_su_k+B_sh_k,
\]

gdzie indeks \(s\) oznacza skalę, a \(\rho(R_s)<1\). Dla zgodności z poprzednią bramką można przyjąć:

\[
H_s=I-R_s.
\]

Tomograf nie widzi żadnego z tych obiektów. Widzi tylko parametry Markowa na brzegu:

\[
M_{s,0}=D_s,
\]

\[
M_{s,k}=B_sR_s^{k-1}B_s^\top,
\qquad k\ge1.
\]

Końcowy błysk jest ich pełną sumą:

\[
G_s
=D_s+\sum_{k\ge1}M_{s,k}
=D_s+B_s(I-R_s)^{-1}B_s^\top.
\]

W języku Schura:

\[
G_s=D_s+B_sH_s^{-1}B_s^\top.
\]

To dokładnie ten sam rodzaj publicznej pamięci, który w v0.29H był liczony bezpośrednio z ukrytych macierzy. Teraz jest dostępny tylko poprzez działanie układu.

## 1.1. Ukrycie proceduralne

Bramka jest ślepa proceduralnie, a nie kryptograficznie. Kod `boundary_oracle.py` jest jedynym komponentem czytającym prywatny payload i zwraca wyłącznie odpowiedzi wejście–wyjście. Zamrożony ewaluator nie odwołuje się bezpośrednio do prywatnych tablic.

Końcowy pakiet zachowuje prywatny payload, aby wynik był odtwarzalny. W rzeczywistym zewnętrznym teście oracle powinno działać na osobnej maszynie albo zostać ujawnione dopiero po committed prognozie.

---

# 2. Część wspólna i różnica nie są ozdobą reprezentacji

Każda z dwóch rodzin posiada dwa publiczne końce:

\[
A_1,A_2,
\qquad
B_1,B_2.
\]

Z ich inwolucji zamiany naturalnie wynikają role:

\[
c_A=\frac{A_1+A_2}{\sqrt2},
\qquad
d_A=\frac{A_1-A_2}{\sqrt2},
\]

\[
c_B=\frac{B_1+B_2}{\sqrt2},
\qquad
d_B=\frac{B_1-B_2}{\sqrt2}.
\]

`c` przechowuje to, co w obrębie rodziny pozostaje wspólne podczas zamiany końców. `d` przechowuje orientację, rozdzielenie i znak różnicy.

Najważniejsze jest jednak to, że pełna pamięć nie składa się tylko z czterech niezależnych liczb. Jest rodziną bloków:

\[
\mathcal M_{s,k}^{\alpha\beta}
=P_\alpha M_{s,k}P_\beta,
\qquad
\alpha,\beta\in
\{A_c,A_d,B_c,B_d\}.
\]

To ten tensor mówi:

- która rola została pobudzona;
- która rola odpowiedziała;
- ile odpowiedź trwała;
- na jakiej skali się pojawiła;
- czy przeszła w część wspólną, różnicę albo drugą rodzinę.

Dlatego samo zapamiętanie „sumarycznej odpowiedzi rodziny A” albo „wspólnej energii obu rodzin” nie zachowuje pełnej tożsamości relacji.

---

# 3. Tomograf sam zaprojektował cztery sondy

Publiczna biblioteka zawierała 14 możliwych sond:

- surowe pobudzenia pojedynczych portów;
- pobudzenia wspólne i różnicowe;
- kombinacje zgodne i przeciwne między rodzinami;
- mieszane pobudzenia wspólność–różnica.

Cel projektowania był zamrożony przed wygenerowaniem wyzwania. Łączył:

1. kryterium D-optymalne — pełną rangę i dobre uwarunkowanie sond;
2. równomierne pokrycie czterech ról;
3. czystość roli względem inwolucji rodzinnych.

Algorytm wybrał:

\[
\boxed{
\{c_A,c_B,d_A,d_B\}.
}
\]

Macierz sond miała:

\[
\kappa(U)=1.
\]

Zbadano wszystkie:

\[
\binom{14}{4}=1001
\]

kwartety. Wybrany zestaw miał dokładnie pierwsze miejsce dla zamrożonego celu; nie było remisu.

Dzięki temu z czterech odpowiedzi:

\[
Y_{s,k}
=[M_{s,k}u_1\;\cdots\;M_{s,k}u_4]
\]

tomograf odtwarzał pełny operator brzegowy:

\[
\boxed{M_{s,k}=Y_{s,k}U^{-1}.}
\]

Nie oznacza to, że cztery sondy zawsze wystarczą dla dowolnego świata. Tutaj wymiar publicznego portu wynosił cztery, odpowiedź była liniowa, a każdy eksperyment zwracał pełny wektor wyjściowy.

[**Optymalność wyboru sond**](figures/03_PROBE_DESIGN_OPTIMALITY.svg)

---

# 4. Minimalna pamięć z macierzy Hankela

Z parametrów Markowa budujemy blokową macierz Hankela:

\[
\mathcal H_s^{(q)}=
\begin{pmatrix}
M_{s,1}&M_{s,2}&\cdots&M_{s,q}\\
M_{s,2}&M_{s,3}&\cdots&M_{s,q+1}\\
\vdots&\vdots&\ddots&\vdots\\
M_{s,q}&M_{s,q+1}&\cdots&M_{s,2q-1}
\end{pmatrix}.
\]

Jej ranga jest minimalnym wymiarem stanu potrzebnego do realizacji całej obserwowanej odpowiedzi:

\[
\boxed{r_s=\operatorname{rank}\mathcal H_s.}
\]

Jest to **minimalna pamięć dostępna z brzegu**, a nie liczba prywatnych nazw gałęzi zadanych przez generator.

Wynik ślepy:

- końcowy rząd pamięci: **28/28 poprawnie**;
- cały profil po sześciu skalach: **28/28 poprawnie**.

## 4.1. Ten sam błysk, cztery różne pamięci

W jednej grupie wszystkie cztery światy miały dokładnie ten sam końcowy operator \(G_L\), lecz minimalne rzędy:

\[
4,5,6,7.
\]

To ścisłe no-go dla tezy:

\[
\text{końcowy błysk}\Rightarrow\text{wymiar pamięci}.
\]

Jedna statyczna forma może być sumą wielu różnych historii czasowych.

## 4.2. Ta sama końcowa dynamika, różna historia wzrostu

Druga grupa miała:

- ten sam końcowy błysk;
- tę samą pełną końcową odpowiedź impulsową;
- ten sam końcowy rząd 6.

Różniła się wyłącznie chwilami, w których kolejne mody stawały się dostępne. Profile \(r_s\) były różne i wymagały co najmniej dwóch biernych pomiarów na różnych skalach.

Oznacza to:

\[
\boxed{
\text{pamięć końcowa nie zawiera uporządkowania własnych narodzin.}
}
\]

Aby odzyskać genealogię, potrzebny jest film wielu skal, nie samo końcowe widmo.

[**Różne profile wzrostu tej samej pamięci końcowej**](figures/08_MEMORY_RANK_PROFILES.svg)

---

# 5. Drabina identyfikowalności

Wyzwanie zawierało siedem grup po cztery światy. W każdej grupie sześć par miało identyczny końcowy błysk. Łącznie:

\[
7\cdot\binom42=42
\]

pary były całkowicie sklejone na poziomie endpointu.

Kolejne poziomy tomografii rozdzieliły:

| Poziom obserwacji | Rozdzielone pary |
|---|---:|
| końcowy błysk | 0/42 |
| końcowa dynamika | 18/42 |
| bierne odpowiedzi wielu skal | 24/42 |
| pełna biblioteka interwencji | 36/42 |
| nierozróżnialny iloraz | 6/42 |

Powstaje operacyjna drabina:

\[
\boxed{
\text{błysk}
\prec
\text{dynamika}
\prec
\text{skala}
\prec
\text{interwencja}
\prec
\text{publiczna klasa równoważności}.
}
\]

Każdy kolejny poziom wnosi nowy typ pytania do układu. Nie ma jednak gwarancji, że skończona rodzina pytań odtworzy prywatne wnętrze jednoznacznie.

[**Drabina identyfikowalności**](figures/01_IDENTIFIABILITY_LADDER.svg)

---

# 6. Pamięć części wspólnej i różnicy

Bramka zawierała dwie symetryczne kontrole.

## 6.1. Genealogie różniące się wyłącznie pamięcią różnicy

Cztery światy miały identyczne wszystkie odpowiedzi w przekroju wspólnym:

\[
P_C M_{s,k}^{(i)}P_C
=
P_C M_{s,k}^{(j)}P_C.
\]

Po zachowaniu tylko części wspólnej:

\[
0/6
\]

par było rozróżnialnych.

Sonda \(d_A\) na jednej odpowiedniej skali rozdzieliła wszystkie sześć par.

## 6.2. Genealogie różniące się wyłącznie pamięcią wspólną

W grupie dualnej wszystkie odpowiedzi różnicowe były identyczne. Po zachowaniu tylko różnicy ponownie:

\[
0/6
\]

par było rozróżnialnych.

Jedna sonda \(c_A\) wystarczyła do rozdzielenia wszystkich.

## 6.3. Utrata wymiaru pamięci

W tych grupach oraz w dwubitowej kontroli interwencyjnej:

\[
r_{\rm full}=6,
\]

podczas gdy:

\[
r_{\rm common}=3,
\qquad
r_{\rm difference}=3.
\]

Każdy osobny widok jest poprawny, lecz widzi tylko połowę minimalnej pamięci.

W całym wyzwaniu średnie rzędy końcowe wyniosły:

\[
\overline r_{\rm full}=5.929,
\]

\[
\overline r_{\rm common}=4.643,
\qquad
\overline r_{\rm difference}=4.643.
\]

To nie dowodzi uniwersalnej równości ani podziału 50/50. Pokazuje mechanizm: zwinięcie jednej roli może nie tylko utracić szczegół, ale **zmienić minimalny wymiar ontologii odtwarzanej przez obserwatora**.

[**Rozróżnialność po zachowaniu lub usunięciu ról**](figures/02_COMMON_DIFFERENCE_SEPARABILITY.svg)

[**Rząd pamięci w różnych przekrojach**](figures/04_MEMORY_ORDER_BY_VIEW.svg)

---

# 7. Interwencje jako pamięć kontrfaktyczna

Dwie genealogie mogą odpowiadać identycznie na wszystko, co wydarzyło się naturalnie, a różnić się tym, **co zrobiłyby po określonym zaburzeniu**.

Wtedy ich tożsamość nie mieści się w samej historii biernej. Mieści się w rodzinie kontrfaktycznych odpowiedzi.

Dla zbioru interwencji \(\mathcal J\) tomograf szukał najmniejszego zestawu:

\[
\mathcal J^*
=\arg\min_{\mathcal J}|\mathcal J|
\]

spełniającego:

\[
\forall i\ne j\quad
\exists J\in\mathcal J,\;q:
\|Y_i(q,J)-Y_j(q,J)\|>\varepsilon.
\]

Ponieważ grupa liczyła cztery światy, istniało sześć par do pokrycia. Problem rozwiązano dokładnie przez przeszukanie zbiorów pokrywających, a następnie porównano z algorytmem zachłannym.

## 7.1. Jedna interwencja

Cztery światy miały identyczne odpowiedzi bierne na wszystkich skalach. Jedna interwencja:

```text
J0_LOCAL_MEMORY_PULSE
```

rozdzieliła wszystkie sześć par.

## 7.2. Dwa niezależne bity różnicowe

Najważniejsza grupa miała dwie niezależne różnice genealogiczne:

- jedną zapisaną w różnicowym kanale rodziny A;
- drugą w różnicowym kanale rodziny B.

Interwencja:

```text
J1_A_DIFFERENCE_PULSE
```

odczytywała pierwszy bit, lecz sklejała światy różniące się drugim.

Interwencja:

```text
J2_B_DIFFERENCE_PULSE
```

odczytywała drugi bit, lecz sklejała pierwszy.

Jedyny minimalny zestaw wyniósł:

\[
\boxed{
\{J1_{A,d},J2_{B,d}\}.
}
\]

Obie interwencje należały do przecięcia wszystkich minimalnych rozwiązań, więc obie były konieczne.

Co więcej, po projekcji `COMMON_ONLY` żadna z nich nie rozdzielała genealogii. Informacja kontrfaktyczna znajdowała się dokładnie w pamięci różnicy obu rodzin.

[**Minimalna liczba interwencji**](figures/06_MINIMAL_INTERVENTIONS.svg)

---

# 8. Co naprawdę znaczy „aktywne” w tej wersji

Sondy publiczne zostały wybrane przed odczytem prywatnych światów na podstawie zamrożonego kryterium geometrycznego. Dla każdego rozróżnialnego endpoint-clusteru algorytm zachłanny znalazł eksperymenty o tej samej minimalnej liczbie co dokładne przeszukanie.

Jednak ewaluator wykonał pełny skończony survey:

\[
4816
\]

zapytań oracle, aby:

- obliczyć wszystkie certyfikaty;
- udowodnić minimalność zestawów;
- odróżnić prawdziwą nierozróżnialność od braku odpowiedniej próby.

Nie jest to jeszcze internetowy eksperymentator, który ponosi realny koszt każdej interwencji i zatrzymuje się po absolutnie minimalnej liczbie wykonanych prób.

Dlatego poprawny werdykt brzmi:

```text
PASS_EXACT_ACTIVE_DESIGN_FROM_FINITE_BOUNDARY_RESPONSE_BANK
OPEN_ONLINE_BUDGETED_ACTIVE_SELECTION
```

Następna wersja powinna wybierać każdą kolejną interwencję przed poznaniem odpowiedzi pozostałych kandydatów, aktualizować posterior albo zbiór wersji i zatrzymywać się po osiągnięciu zadanego poziomu identyfikowalności.

---

# 9. Rzeczywista granica: prywatne wnętrze nie ma jednoznacznych nazw

Cztery światy różniły się prywatną permutacją ukrytych współrzędnych. Macierze i nazwy odnóg były inne, ale każda permutacja zachowywała:

- wszystkie odpowiedzi impulsowe;
- wszystkie skale;
- wszystkie sześć interwencji;
- cały profil minimalnej pamięci.

Dla wszystkich sześciu par:

\[
Y_i(q,J)=Y_j(q,J)
\]

w całym dopuszczalnym języku eksperymentalnym.

Tomograf wydał:

```text
OBSERVATIONAL_EQUIVALENCE
```

zamiast wymyślać rozróżnienie.

To jest więcej niż techniczna przeszkoda. Pokazuje, że publicznym obiektem nie są prywatne etykiety macierzy \(B,H\), lecz klasa:

\[
[B,H]_{\partial,\mathcal J}.
\]

Minimalna realizacja układu liniowego jest określona tylko do legalnej zmiany współrzędnych stanu. Interwencje mogą zmniejszyć tę klasę równoważności, ale nie muszą jej usunąć.

Dlatego właściwy wynik tomografu nie brzmi:

> „odtworzyłem prawdziwą ukrytą gałąź numer 7”.

Brzmi:

> „odtworzyłem najmniejszą pamięć, jej profil skali i wszystkie różnice, które przeżywają publiczne sondy oraz dopuszczalne interwencje”.

---

# 10. Odporność

Główny test był dokładny algebraicznie. Po unblind wykonano osobny audyt, dodając szum do dynamicznej części odpowiedzi brzegowych i uśredniając osiem powtórzeń.

| Względny szum | Rząd pamięci | Klasa genealogii | Fałszywe rozbicie klasy równoważności |
|---:|---:|---:|---:|
| \(0\)–\(10^{-4}\) | 100% | 100% | 0 |
| \(3\cdot10^{-4}\) | 85,7% | 100% | 0 |
| \(10^{-3}\) | 85,7% | 100% | 0 |
| \(3\cdot10^{-3}\) | średnio 85,1% | 71,4% | 0 |

Spadek rzędu pamięci był konserwatywny: słabe mody znikały pod progiem. Nie obserwowano tworzenia fałszywych dodatkowych wymiarów ani rozbijania prawdziwej klasy gauge.

To nadal uproszczony audyt:

- szum był gaussowski;
- próbki były niezależne;
- system nie dryfował;
- porty nie zmieniały kalibracji;
- interwencje były powtarzalne.

[**Granica odporności**](figures/05_ROBUSTNESS_FRONTIER.svg)

---

# 11. Najważniejszy wynik pojęciowy

W v0.29H tożsamość rodziny była chroniona przez projektory blokowe. W v0.29I widać dokładniej, **co musi być zapamiętane na brzegu**, aby ta tożsamość nie została zredukowana do jednego sumarycznego kanału.

Dla każdej rodziny potrzebujemy jednocześnie:

- części wspólnej — co pozostaje niezmienne podczas zamiany lokalnych końców;
- różnicy — jak rodzina zachowuje orientację i rozróżnia własne strony;
- transportu między tymi rolami i drugą rodziną;
- historii czasowej;
- historii skali;
- reakcji kontrfaktycznej.

Najczystsza definicja publicznej tożsamości relacji po tej bramce brzmi:

\[
\boxed{
\mathcal I_{AB}
=
\left[
\{P_\alpha M_{s,k}^{(J)}P_\beta\}
\right]_{
\alpha,\beta\in\{A_c,A_d,B_c,B_d\},
\;s,k,J
}.
}
\]

To nie jest jedna liczba ani jeden punkt. Jest to **typowana rodzina możliwych odpowiedzi**, zachowana przy legalnej zmianie ukrytych współrzędnych.

W tym sensie część wspólna i różnica nie konkurują. Razem tworzą minimalny interfejs, przez który każda rodzina może pozostać sobą podczas związania z drugą.

---

# 12. Nowa interpretacja pamięci ślepych dróg

Poprzednia bramka pokazała, że zakończone odnogi mogą pozostawić pamięć Schura konieczną dla końcowego kanału. Obecna pokazuje coś uzupełniającego:

> Z brzegu nie musimy odtwarzać każdej odnogi, aby odtworzyć jej konieczny wpływ.

Minimalna realizacja Hankela kompresuje wszystkie prywatne ścieżki do najmniejszego stanu, który reprodukuje pełną rodzinę odpowiedzi.

Dwie różne sieci mogą więc mieć:

- różne liczby nazwanych gałęzi;
- inne macierze \(B,H\);
- inne prywatne współrzędne;

lecz tę samą minimalną pamięć publiczną.

To sugeruje dwa odrębne znaczenia pamięci:

1. **pamięć genealogiczna prywatna** — rzeczywisty szczegół drogi;
2. **pamięć wystarczająca publicznie** — najmniejszy stan potrzebny do zachowania wszystkich odróżnialnych konsekwencji tej drogi.

Tomograf brzegowy odzyskuje drugą. Pierwszą może odzyskać tylko do stopnia, w jakim pozostawia kontrfaktycznie rozróżnialny ślad.

---

# 13. Co to zmienia dla tomografu praw

Prawo nie powinno być utożsamiane wyłącznie z końcowym operatorem:

\[
G_L.
\]

Pełniejszy publiczny kod prawa ma postać:

\[
\boxed{
\mathfrak L
=
\left(
G_L,
\{M_{s,k}\},
\{r_s\},
\{M_{s,k}^{(J)}\},
\sim_{\partial,\mathcal J}
\right).
}
\]

Składniki oznaczają odpowiednio:

- końcową formę;
- odpowiedź czasową;
- filiację po skali;
- kontrfaktyczne reakcje;
- granicę nierozróżnialności.

Dwie formuły mogą mieć ten sam wynik statyczny, lecz różną pamięć. Dwie pamięci mogą mieć tę samą końcową dynamikę, lecz inną filiację. Dwie filiacje mogą być biernie identyczne, lecz różnić się interwencyjnie. Po wyczerpaniu wszystkich legalnych pytań pozostaje klasa równoważności, którą należy traktować jako jeden publiczny obiekt.

To jest bardziej uniwersalne niż szukanie równania w ustalonej bibliotece.

---

# 14. Znaczenie dla gałęzi Weila i RH

Bramka nie używała liczb pierwszych ani jąder Weila i nie stanowi postępu dowodowego RH sama w sobie.

Daje jednak ważną dyscyplinę dla dalszej ścieżki:

1. dodatnia końcowa kompresja nie identyfikuje ukrytej pamięci;
2. trzeba odtwarzać rodzinę odpowiedzi po cutoffach i skalach;
3. część arytmetyczna i archimedesowa powinny zachować zarówno kanał wspólny, jak i różnicowy;
4. różne faktoryzacje Schura należy utożsamiać, jeżeli są publicznie równoważne;
5. twierdzenie o dodatniości musi dotyczyć całej dopuszczalnej klasy testów, a nie jednego końcowego portu;
6. interwencją arytmetyczną musiałaby być legalna zmiana cutoffu, funkcji testowej albo lokalnego czynnika, nie ręczne usunięcie niewygodnego modu.

Najważniejsze no-go brzmi:

\[
\boxed{
\text{nie wolno utożsamić jednej dogodnej prywatnej realizacji }B,H
\atop
\text{z jedyną ontologią pełnej formy Weila.}
}
\]

Potencjalny dowód musi przeżyć zmianę realizacji i opierać się na publicznym niezmienniku.

---

# 15. Ograniczenia

Wynik jest mocny wewnątrz zamrożonego zadania, ale zakres bramki jest nadal ograniczony.

1. Światy były liniowe i stacjonarne na każdej skali.
2. Czas był dyskretny, a pamięć wykładnicza.
3. Publiczny wymiar portu wynosił cztery.
4. Wiadomo było, które dwa porty tworzą rodzinę A, a które B.
5. Biblioteka interwencji była skończona i podana.
6. Ewaluator wykonał pełny survey biblioteki, aby certyfikować minimalność.
7. Główny test był dokładny; szum badano post hoc.
8. Genealogia prywatna była syntetyczna.
9. Nie testowano narodzin nowego portu ani zmiany liczby rodzin.
10. Nie testowano układu ciągłego, kwantowego ani pola na nieznanej topologii.

Dlatego nie należy interpretować wyniku jako dowodu, że każda rzeczywista relacja ma skończoną minimalną pamięć liniową.

---

# 16. Następny właściwy próg

Największe pozostałe ułatwienia są dwa.

## 16.1. Budżetowany tomograf online

Algorytm powinien widzieć jedną nieznaną realizację, wybrać pierwszą sondę, zobaczyć odpowiedź i dopiero wtedy zdecydować o kolejnym eksperymencie. Powinien zatrzymać się, gdy:

- posterior jednej klasy przekroczy próg;
- minimalny rząd pamięci się ustabilizuje;
- albo wszystkie pozostałe hipotezy są równoważne w dopuszczalnym języku.

## 16.2. Narodziny samych rodzin

Nie należy podawać parowania portów. Z surowego wielokanałowego strumienia model powinien sam odkryć:

- które kanały tworzą rodzinę;
- jaka inwolucja definiuje część wspólną i różnicę;
- kiedy rodzina zachowuje tożsamość mimo zmiany bazy;
- czy potrzebny jest nowy port.

Dopiero wtedy przejdziemy od:

\[
\text{znana membrana}\rightarrow\text{ukryte wnętrze}
\]

do:

\[
\boxed{
\text{surowy przepływ}
\rightarrow
\text{narodziny membran}
\rightarrow
\text{część wspólna/różnica}
\rightarrow
\text{minimalna pamięć}
\rightarrow
\text{genealogia publiczna}.
}
\]

---

# 17. Ostateczny obraz

Bramka potwierdziła cztery różne poziomy pamiętania:

\[
\boxed{
\begin{aligned}
\text{błysk}&:\text{ co pozostało na końcu},\\
\text{dynamika}&:\text{ jak wnętrze oddaje przeszłość},\\
\text{skala}&:\text{ kiedy pamięć stawała się dostępna},\\
\text{interwencja}&:\text{ czym układ mógłby się różnić kontrfaktycznie}.
\end{aligned}
}
\]

Część wspólna przechowuje możliwość spotkania. Różnica przechowuje to, **kto i z której strony** wniósł tę możliwość. Bez wspólności relacja traci kanał złączenia. Bez różnicy traci genealogiczną orientację.

Najkrótszy wynik brzmi:

\[
\boxed{
\text{Tożsamość głębokiej relacji jest minimalną pamięcią wszystkich}
\atop
\text{wspólnych i różnicowych odpowiedzi, które przeżywają transport, skalę i interwencję.}
}
\]

[**Schemat całej bramki**](figures/07_BOUNDARY_ONLY_GATE_SCHEMA.svg)
