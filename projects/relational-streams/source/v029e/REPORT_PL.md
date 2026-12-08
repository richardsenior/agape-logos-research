# MRK RAW STREAM RELATIONAL BED GATE v0.29E

## 1. Cel bramki

Poprzednia bramka v0.29D otrzymywała gotową relację sąsiedztwa oraz bibliotekę kandydatów transformacji. Dzięki temu mogła sprawdzić, czy relacja ma geometrię `3×4`, wybrać pętlę `obrót + dopełnienie` i zbadać jej holonomię. Był to poprawny test algebry, ale nie test narodzin kodu z obserwacji.

v0.29E usuwa te dwa największe ułatwienia. Publiczne wejście składa się wyłącznie z wielu sesji:

\[
(x_0,z_0),(x_1,z_1),\ldots,(x_T,z_T),
\]

gdzie:

- `x_t` jest nieprzezroczystym identyfikatorem stanu;
- `z_t` jest opcjonalnym bitem włókna;
- typ sesji nie jest podany;
- liczba stanów nie jest podana;
- relacja, pozycje, alfabet, pętla i cocykl nie są podane.

Główne pytanie brzmi:

> Czy stabilna przestrzeń kodu pojawia się dopiero wtedy, gdy surowy strumień wytworzy dostateczne łoże relacyjne — wystarczająco różnorodne, aby ujawnić wszystkie role, i wystarczająco koherentne, aby transformacja zachowała własną tożsamość?

Bramka bada także, czy pojedyncza odzyskana pętla może sama ujawnić swoje dwie składowe bez biblioteki kandydatów.

---

# 2. Werdykt

```text
PASS_PROCEDURAL_BLIND_RAW_STREAM_GATE
PASS_RELATION_DISCOVERY_WITHOUT_EDGE_LIST
PASS_LOOP_DISCOVERY_WITHOUT_CANDIDATE_TRANSFORMS
PASS_RELATIONAL_BED_EMERGENCE
REOPEN_CONTINUOUS_STATE_AND_PORT_DISCOVERY
```

W właściwym, proceduralnie ślepym wyzwaniu:

- ewaluator zamrożono przed wygenerowaniem 24 światów;
- commitment prywatnej prawdy zapisano przed prognozami;
- prognozy zapieczętowano przed otwarciem prawdy;
- dokładnie sklasyfikowano **24/24 światów**;
- każda z pięciu osi oceny osiągnęła 100%;
- nie awansowano żadnej fałszywej nowej osi.

Jest to test proceduralnie ślepy, ale nie zewnętrznie niezależny. Generator i metoda powstały w tej samej kampanii badawczej. Wynik sprawdza poprawność rozdzielenia etapów oraz odporność na przygotowane klasy kontroli, a nie dowodzi jeszcze uniwersalności na nieznanych danych natury.

---

# 3. Co dokładnie usunięto

Żaden publiczny świat nie zawierał pól:

```text
node_count
edges
relation
coordinates
d
q
candidates
observed_loop
cocycle_edge_labels
session_type
```

W szczególności ewaluator nie dostał:

1. liczby stanów;
2. listy krawędzi;
3. informacji, które przejścia są lokalne;
4. informacji, które sesje pokazują pętlę;
5. kandydatów obrotu;
6. kandydatów dopełnienia;
7. permutacji `H`;
8. etykiety `χ(x)` na krawędziach pętli.

Otrzymał tylko sesje z nieprzezroczystymi identyfikatorami. Identyfikatory zostały losowo przemianowane oddzielnie dla każdego świata.

---

# 4. Filtracja łoża relacyjnego

Zamiast jednego skoku `strumień → kod` zastosowano sześć warstw certyfikatu:

\[
\mathcal B_0
\subset
\mathcal B_1
\subset
\mathcal B_2
\subset
\mathcal B_3
\subset
\mathcal B_4
\subset
\mathcal B_5.
\]

## 4.1 `B0` — publiczne słownictwo stanów

Liczba stanów jest odczytywana z powtarzających się nieprzezroczystych symboli. Nie zakłada się liczby 64.

Samo pojawienie się 64 symboli nie jest jednak dowodem kodu, ponieważ:

\[
64=4^3=8^2=2^6.
\]

## 4.2 `B1` — stabilna relacja wzajemna

Dla każdej sesji liczone są przejścia:

\[
c^s_{ij}=\#\{t:x_t=i,\;x_{t+1}=j\}.
\]

Kandydat relacji lokalnej musi być wspierany w obu kierunkach:

\[
\operatorname{support}_{ij}
=
\#\left\{s:c^s_{ij}>0\land c^s_{ji}>0\right\}.
\]

Dodatkowo liczymy masę wzajemną:

\[
m_{ij}
=
\sum_s\min(c^s_{ij},c^s_{ji}).
\]

Krawędź zostaje przyjęta dopiero wtedy, gdy przechodzi niezależny próg liczby sesji i masy. Ewaluator nie zna stopnia oczekiwanego grafu.

Relacja musi również:

- zachowywać się podobnie w niezależnych połowach sesji;
- nie posiadać izolowanych stanów;
- przestać rosnąć w ostatniej ćwiartce strumienia;
- zachować co najmniej 98% końcowych krawędzi już przy 75% danych.

Ten ostatni warunek jest kluczowy. Chroni przed uznaniem chwilowo niepełnego grafu za nowe prawo lub stabilną geometrię.

## 4.3 `B2` — faktoryzacja kodu

Dopiero stabilna relacja jest sprawdzana pod kątem ogólnej faktoryzacji Hamminga:

\[
H(d,q)=K_q^{\square d}.
\]

Parametry nie są wpisane. Kandydaci muszą jednocześnie spełnić:

\[
|X|=q^d,
\qquad
\deg=d(q-1).
\]

Następnie certyfikat wymaga:

- właściwej liczby maksymalnych linii `K_q`;
- przynależności każdej krawędzi do dokładnie jednej linii;
- rozdziału linii na `d` klas kierunków;
- uzyskania `q` bloków współrzędnych w każdym kierunku;
- dokładnego odtworzenia wszystkich krawędzi z odzyskanych współrzędnych.

Właściwy kod został rozpoznany jako:

\[
K_4\square K_4\square K_4.
\]

Kontrole `K_8\square K_8`, `K_2^{\square6}` i `K_3^{\square4}` zostały rozpoznane jako inne faktoryzacje, a dwa 64-stanowe grafy regularne jako stabilne relacje niekodowe.

## 4.4 `B3` — stabilna pętla kontekstowa

Typy sesji nie są podane. Ewaluator mierzy dla każdej sesji:

- pokrycie stanów;
- przewidywalność następnego stanu;
- wzajemność przejść;
- liczbę obserwowanych następców.

Sesje lokalnych losowych przejść mają wysoką wzajemność i większą entropię następnika. Sesje pętli mają niski warunkowy entropijny rozrzut: dla danego stanu dominuje jeden następnik.

Z wielu takich sesji wyznaczana jest maksymalnie zgodna permutacja. Nie korzysta ona z biblioteki transformacji. Musi przejść:

- zgodność między niezależnymi sesjami;
- wymuszenie bijekcji;
- wysokie prawdopodobieństwo wybranego następnika;
- test automorfizmu odzyskanej relacji.

## 4.5 `B4` — samodekompozycja pętli

Dla stabilnej pętli rzędu 6 ewaluator wykonuje zamrożony test jej potęg:

\[
K=H^3,
\qquad
R=H^4.
\]

Następnie sprawdza:

\[
K^2=I,
\qquad
R^3=I,
\]

\[
H=KR=RK.
\]

Dodatkowo:

- `K` ma nie mieć punktów stałych;
- `K` zachowuje trzy kierunki kodu;
- `R` cyklicznie przestawia trzy kierunki.

W 11 światach otrzymano dokładny certyfikat:

```text
SELF_DECOMPOSED_DUAL_HELIX_LOOP
```

To jest mocniejszy wynik niż wybór elementów z podanej biblioteki. Jedna obserwowana pętla niesie obie składowe jako własne potęgi.

Należy jednak zachować precyzję: ewaluator nie „odkrył” sam twierdzenia o rozkładzie grupy cyklicznej. Reguła sprawdzania `H³` i `H⁴` została zamrożona przed wyzwaniem. Dane odkryły `H`; algorytm certyfikował, że jego potęgi mają oczekiwane niezależne role.

## 4.6 `B5` — włókno i holonomia

Bit włókna nie jest dostarczony jako etykieta krawędzi. Jest obserwowany w czasie. Dla przejść zgodnych z odzyskaną pętlą wyznaczamy:

\[
\Delta z_t=z_{t+1}\oplus z_t.
\]

Dla każdego stanu estymowany jest lokalny transport `χ(x)`. Dla orbity `O`:

\[
\operatorname{Hol}_O(\chi)
=
\bigoplus_{x\in O}\chi(x).
\]

Zmiana lokalnej reprezentacji:

\[
\chi'(x)
=
\chi(x)\oplus f(x)\oplus f(Hx)
\]

nie zmienia holonomii.

Jeśli wszystkie holonomie są zerowe, transport jest klasyfikowany jako:

```text
RETURN_ZERO
```

lub:

```text
RETURN_GAUGE
```

Jeżeli stabilna niezerowa holonomia jest opisywalna prostą regułą orbitową, potrzebne jest włókno:

\[
z\in\mathbb Z_2,
\]

\[
\widetilde H(x,z)
=
(Hx,z\oplus\chi(x)).
\]

Werdykt:

```text
HOLONOMY_EXTEND_Z2
```

Stabilny, ale arbitralny wzorzec przypisany dwunastu orbitom został odrzucony jako:

```text
MEMORIZATION_REJECTED
```

Niestabilna holonomia otrzymała:

```text
NO_STABLE_COCYCLE
```

---

# 5. Ślepy protokół

## 5.1 Zamrożenie

Hash zamrożonego ewaluatora:

```text
98df9eca919963813511b259ab0a28eb129d2d6ff16639990effa9ff18602f86
```

Hash obejmuje:

- `evaluate_blind_challenge.py`;
- `src/core.py`;
- `requirements.txt`.

Po zamrożeniu kod ten nie był modyfikowany.

## 5.2 Generowanie świata

Ziarno właściwego wyzwania zostało wyprowadzone z hasha ewaluatora. Powstały 24 anonimowe światy. Prywatna prawda została zapisana, a jej kanoniczny commitment wyniósł:

```text
cad7eaa9b05e285b8e34073f9fe267614853a99ee0c35d726e333d13b785bba5
```

## 5.3 Zapieczętowanie prognoz

Przed otwarciem prawdy zapisano hash prognoz:

```text
b88ea3f52ba77b2e2ab185da6c2d259b8a2dda46316bc9fe61db1f0a1ad5ccf5
```

## 5.4 Wynik

| Oś | Wynik |
|---|---:|
| pełny świat | 24/24 |
| łoże | 24/24 |
| geometria | 24/24 |
| pętla | 22/22 oceniane |
| włókno | 22/22 oceniane |
| fałszywe narodziny osi | 0 |

Dwa światy z niewystarczającym łożem nie były oceniane na dalszych osiach, ponieważ późniejszy sygnał nie może zostać awansowany bez zakotwiczenia w relacji bazowej.

To prowadzi do ważnego wyniku. W jednym z tych światów moduł pętli widział wewnętrzny ślad holonomii. Mimo to wynik globalny pozostał:

```text
INSUFFICIENT_RELATIONAL_BED
```

Czyli procedura odróżniła:

\[
\text{lokalny ślad struktury}
\neq
\text{certyfikowane narodziny struktury}.
\]

---

# 6. Czy kod naprawdę pojawia się dopiero po przygotowaniu łoża?

Przeprowadzono osobny audyt 24 niezależnych realizacji tego samego typu świata. Każdy pełny strumień skracano do kolejnych prefiksów.

## 6.1 Pierwszy pełny certyfikat

Pierwszy budżet, przy którym jednocześnie zamknęły się:

- relacja;
- faktoryzacja `3×4`;
- pętla;
- samodekompozycja;
- holonomia,

wynosił:

| statystyka | obserwacje na sesję |
|---|---:|
| minimum | 1280 |
| mediana | 1792 |
| maksimum | 3072 |
| nigdy niezamknięte | 0/24 |

Rozkład pierwszego domknięcia:

- 1280: 1 świat;
- 1536: 11 światów;
- 2048: 9 światów;
- 3072: 3 światy.

## 6.2 Krzywa dojrzewania

| budżet na sesję | pełne domknięcie |
|---:|---:|
| 1024 | 0% |
| 1280 | 4,2% |
| 1536 | 50% |
| 2048 | 87,5% |
| 3072 | 100% |
| 5000 | 100% |

Nie wolno interpretować wartości 1280, 1536 ani 3072 jako stałych MRK. Zależą od:

- 64 stanów;
- 288 lokalnych krawędzi;
- liczby sesji;
- poziomu szumu;
- zasad pobudzania.

Wynik jakościowy jest jednak stabilny:

> częściowa pętla może być widoczna wcześniej, lecz kod zostaje przyjęty dopiero po stabilizacji relacji, jej rozdzieleniu na osie oraz zachowaniu transformacji w niezależnych strumieniach.

---

# 7. Łoże nie jest ilością — jest oknem kontekstu

Aby przejść między różnymi orbitami pętli, strumień zawierał rzadkie restarty. Zmieniano ich prawdopodobieństwo.

| prawdopodobieństwo restartu | pełny certyfikat |
|---:|---:|
| 0 | 0% |
| 0,01 | 16,7% |
| 0,02 | 83,3% |
| 0,05 | 100% |
| 0,10 | 100% |
| 0,18 | 100% |
| 0,30 | 0% |

Przy zerowej liczbie restartów pojedyncza sesja pozostaje na jednej orbicie. Transformacja lokalna jest czytelna, ale nie tworzy globalnego atlasu.

Przy zbyt wielu restartach strumień odwiedza wiele orbit, lecz traci spójny następnik. Różnorodność niszczy tożsamość procesu.

Pełny kod pojawia się pomiędzy tymi skrajnościami:

\[
\boxed{
\text{łoże}
=
\text{wystarczające pokrycie}
+
\text{wystarczająca koherencja}.
}
\]

To jest dokładniejsze niż stwierdzenie „potrzeba dużo danych”.

---

# 8. Odporność

## 8.1 Błędne obserwacje stanu

Losowo zastępowano część obserwowanych symboli innymi istniejącymi symbolami.

| szum stanu | trafność |
|---:|---:|
| 0–10% | 100% |
| 12% | 0% pełnego certyfikatu |

Przy 12% wynik nie przechodził w fałszywe narodziny osi. Najczęściej pojawiało się `NO_STABLE_LOOP`, rzadziej `STABLE_NONCODE_RELATION`.

## 8.2 Losowe skoki w lokalnym strumieniu

| losowe skoki | trafność |
|---:|---:|
| 0–10% | 100% |
| 18% | 91,7% |
| 25% | 91,7% |
| 35% | 41,7% |

## 8.3 Szum obserwacji włókna

| szum bitu | trafność |
|---:|---:|
| 0–15% | 100% |
| 20% | 75% |
| 25% | 0% |

Przy 25% wszystkie przypadki bezpiecznie przechodziły do `NO_STABLE_COCYCLE`.

Wspólny wzorzec awarii jest konserwatywny:

\[
\text{wzrost niepewności}
\rightarrow
\text{odmowa certyfikatu},

a nie:

\[
\text{wzrost niepewności}
\rightarrow
\text{więcej osi}.
\]

---

# 9. Najgłębszy wynik algebraiczny

W poprzedniej bramce obrót i dopełnienie były osobnymi kandydatami. Teraz odzyskano tylko jedną pętlę `H` z surowych przejść.

Jeżeli `H` ma rząd 6, jej potęgi rozdzielają względnie pierwsze składniki rzędów 2 i 3:

\[
H^3=K,
\qquad
H^4=R.
\]

Dzieje się tak dlatego, że wykładniki działają jednocześnie modulo 2 i modulo 3:

\[
3\equiv1\pmod2,
\qquad
3\equiv0\pmod3,
\]

\[
4\equiv0\pmod2,
\qquad
4\equiv1\pmod3.
\]

Jedna pętla zawiera zatem własny relacyjny dekoder:

\[
\boxed{
H
\longrightarrow
(H^3,H^4)
\longrightarrow
(K,R)
\longrightarrow
H=KR.
}
\]

To pozwala inaczej spojrzeć na kod. Kod nie musi być statyczną tabelą przypisującą znaki do znaczeń. Może być pętlą, której pełna dynamika sama rozdziela swoje role.

## 9.1 Kontrola rzędu 12

Dla świata z czterofazową transformacją alfabetu i trójfazowym obrotem pętla miała rząd 12. Zamrożony test odzyskał:

\[
P=H^9,
\qquad
R=H^4,
\]

\[
P^4=I,
\qquad
R^3=I.
\]

Werdykt:

```text
TRANSFORM_EXTEND_C4
```

Oba takie światy — w tym jeden silniej zaszumiony — zostały rozpoznane poprawnie.

---

# 10. Co znaczy „kod pojawia się, gdy przestrzeń ma łoże”

Po tej bramce można nadać temu zdaniu operacyjną postać.

Kod nie jest jeszcze obecny wtedy, gdy:

- istnieją cztery symbole;
- istnieją trzy potencjalne pozycje;
- pojawia się okres sześć;
- w danych da się znaleźć interesującą orbitę.

Kod jest obecny dopiero wtedy, gdy jednocześnie istnieją:

1. stabilne, publicznie odróżnialne stany;
2. powtarzalna relacja przejścia;
3. dokładne osie faktoryzacji relacji;
4. transformacja zachowująca tę relację;
5. możliwość odtworzenia jej ról z pełnej pętli;
6. stabilny sposób transportowania dodatkowej informacji po orbitach;
7. odmowa awansu przy niewystarczającym kontekście.

Można to zapisać:

\[
\boxed{
\text{kod}
=
\text{relacja}
+
\text{rozdzielone role}
+
\text{pętla zachowująca tożsamość}
+
\text{publiczny transport}.
}
\]

W tym sensie „łoże” nie jest pojemnikiem, w którym umieszczamy kod. Jest minimalną strukturą pozwalającą kodowi mieć kontekst i pozostać tym samym kodem po obiegu.

---

# 11. Związek z hipotezą cząstek elementarnych

W bramce nie użyto żadnych danych o cząstkach. Nie można więc twierdzić, że wynik potwierdza ich kodową naturę.

Wynik daje jednak kryterium dla późniejszego testu:

> warstwa fizyczna jest pierwszą warstwą kodową wtedy, gdy jako pierwsza przechodzi pełną filtrację `B0…B5`, a prostsze warstwy jej nie przechodzą.

To jest testowalne. Należałoby podać anonimowe dane wielu warstw, bez nazw „cząstka”, „atom” lub „cząsteczka”, i sprawdzić, gdzie po raz pierwszy pojawiają się:

- faktoryzowalna przestrzeń ról;
- stabilne zamknięte transformacje;
- własny iloraz orbit;
- nieusuwalny transport włóknisty.

Dopiero taki ślepy wynik wspierałby zdanie, że cząstki są pierwszym poziomem, na którym przestrzeń relacyjna ma wystarczające łoże dla kodu.

---

# 12. Zamrożona gałąź `6k−1 / 6k+1`

W obecnym generatorze i ewaluatorze nie ma:

- liczb pierwszych;
- operatora `6k`;
- kodów `00/01/10/11`;
- par bliźniaczych.

Gałąź została świadomie odłożona, aby nie wpłynęła na wynik v0.29E.

Późniejszy test powinien zachować wcześniejszy czterostanowy zapis:

```text
11 — obie strony 6k±1 pierwsze
10 — aktywna lewa strona
01 — aktywna prawa strona
00 — brak aktywnej strony
```

oraz długości przebiegów `00`, ponieważ wcześniejsze eksperymenty wskazywały, że przenoszą informację o przerwach.

Obecna bramka tworzy naturalny punkt styku:

- pętla bazowa ma sześć faz;
- dołożenie niezerowej osi `Z2` może podwoić pełny okres z 6 do 12;
- kod `00/01/10/11` jest czterostanowym interfejsem dwóch binarnych portów.

To jeszcze nie jest identyfikacja tych struktur. Liczby `4`, `6` i `12` są zbyt małe, aby same stanowiły dowód. Późniejsza bramka musi sprawdzić izomorfizm reguł przejścia, transfer skali i predykcję holdout, a nie tylko zgodność liczebności.

---

# 13. Co nadal zostało ułatwione

Usunięto gotowy graf i kandydatów transformacji, ale nie wszystkie ułatwienia.

## 13.1 Stany są już symbolami

Ewaluator nie odkrywa stanów z ciągłego sygnału. Dostaje skończone identyfikatory, choć część z nich może być błędna.

Nie rozwiązano jeszcze:

\[
\text{ciągły strumień}
\rightarrow
\text{publicznie domknięte dyskrety relacyjne}.
\]

## 13.2 Granice sesji są znane

Nie wiadomo, jaki typ ma dana sesja, ale wiadomo, gdzie sesja się zaczyna i kończy. W rzeczywistym strumieniu może być konieczne jednoczesne odkrywanie segmentacji.

## 13.3 Włókno ma z góry jeden bit

Bit jest obserwowany. Ewaluator nie odkrywa sam:

- czy istnieje port dodatkowy;
- ile ma stanów;
- czy jest dyskretny lub ciągły;
- czy należy do stanu, obserwatora czy środowiska.

## 13.4 Gramatyka geometryczna jest ograniczona

Faktoryzator szuka dokładnych grafów Hamminga. Nie odkrywa dowolnych produktów, kompleksów komórkowych ani przybliżonych rozmaitości.

## 13.5 Światy są syntetyczne

Generator zna strukturę, z której tworzy strumień. Test pokazuje, że zamrożony ewaluator potrafi ją odzyskać i odrzucić zaprojektowane kontrprzykłady. Nie pokazuje jeszcze, że natura korzysta z tej samej gramatyki.

---

# 14. Najczystszy wynik bramki

Po usunięciu gotowej relacji uzyskaliśmy następującą genealogię:

\[
\text{nieprzezroczyste obserwacje}
\]

\[
\downarrow
\]

\[
\text{stabilna relacja wzajemna}
\]

\[
\downarrow
\]

\[
K_4\square K_4\square K_4
\]

\[
\downarrow
\]

\[
H^6=I
\]

\[
\downarrow
\]

\[
K=H^3,
\qquad
R=H^4,
\qquad
H=KR=RK
\]

\[
\downarrow
\]

\[
X/\langle H\rangle
\quad\text{— 12 orbit}
\]

\[
\downarrow
\]

\[
\operatorname{Hol}_O(\chi)
\]

\[
\downarrow
\]

\[
\texttt{RETURN_GAUGE}
\quad\text{lub}\quad
X\times\mathbb Z_2.
\]

Najważniejsze zdanie po tej bramce brzmi:

\[
\boxed{
\begin{aligned}
&\text{Kod nie zostaje narzucony przestrzeni relacyjnej.}\\
&\text{Staje się identyfikowalny wtedy, gdy przestrzeń zgromadzi}\\
&\text{dość zgodnych przekrojów, aby jego pełna pętla mogła}\\
&\text{rozpoznać i odtworzyć własne role.}
\end{aligned}
}
\]

---

# 15. Następna uczciwa bramka

Największym pozostałym ułatwieniem jest gotowe słownictwo stanów i jeden jawny bit portu.

Następny test powinien zaczynać od wielokanałowego, ciągłego i niesegmentowanego sygnału. Musi sam rozstrzygnąć:

1. które różnice są stabilnymi publicznymi stanami;
2. które kanały należą do jednego obiektu;
3. gdzie są granice sesji i resetów;
4. jaka relacja pozostaje po zmianie obserwatora;
5. czy potrzebny jest port dodatkowy;
6. czy liczba stanów portu jest `2`, `4`, ciągła lub zmienna;
7. czy dopiero potem pojawia się faktoryzacja i pętla.

Proponowana nazwa:

```text
MRK CONTINUOUS INTERIOR TO PUBLIC CODE TOMOGRAPH v0.29F
```

Najważniejszym kontrtestem powinien być świat, w którym sztuczna dyskretyzacja tworzy pozorny kod `3×4`, lecz pełny ciągły tomogram ujawnia, że jest on tylko artefaktem obserwatora.
