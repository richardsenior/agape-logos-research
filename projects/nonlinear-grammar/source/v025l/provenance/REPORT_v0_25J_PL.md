# MRK v0.25J — endogeniczne narodziny dekodera atlasu i wzajemna negocjacja chartów

**Pełna nazwa:**  
`MRK_ENDOGENOUS_DECODER_ATLAS_BIRTH_AND_RECIPROCAL_CHART_NEGOTIATION_v0.25J`

## Werdykt

```text
PASS_ENDOGENOUS_DIRECTIONAL_DECODER_BIRTH
PASS_RECIPROCAL_CHART_NEGOTIATION
PASS_NO_RUNTIME_DECODER_CATALOG_OR_GLOBAL_COORDINATE
PASS_EXACT_HOLDOUT_AND_ROUNDTRIP_CERTIFICATION
PASS_GAUGE_COVARIANT_ATLAS_INVARIANCE
PASS_SHARED_BLIND_AXIS_AND_ONE_WAY_REFUSALS
PASS_ZERO_HOLONOMY_GLOBAL_ATLAS_SEAL
PASS_REVERSIBLE_DECODER_VERSION_REOPEN
PASS_v0_25I_RUNTIME_REGRESSION_ANCHOR
STRUCTURAL_CHECKS=54/54
AUTOMATED_TESTS=188/188
CONTROLS_PASS=True
NAMED_AUDIT_PASS=True
PURITY_VIOLATIONS=0
CONDITIONAL_ON_EXACT_2D_RATIONAL_AFFINE_GRAMMAR_MATCHED_SHARED_RETURN_IDENTITIES_AND_FROZEN_VALIDATION_CONTRACT
NO_PHYSICAL_PSYCHOLOGICAL_SEMANTIC_UNIVERSALITY_OR_CRYPTOGRAPHIC_CLAIM
```

Najkrótszy wynik:

\[
\boxed{
\text{centra nie potrzebują gotowego wspólnego języka; mogą urodzić lokalny dekoder z wzajemnie rozpoznanych returnów}
}
\]

ale również:

\[
\boxed{
\text{wzajemna zgodność nie wystarcza, jeżeli obie strony dzielą tę samą ślepą oś}
}
\]

Bramka usunęła największe założenie v0.25I: nowa warstwa runtime nie otrzymuje żadnej gotowej macierzy przejścia pomiędzy chartami. Dokładne mapy użyte do generacji świata istnieją tylko po stronie audytora. Kernel widzi wyłącznie lokalne pary wspólnych returnów, ich proweniencję oraz niezależne zdarzenia holdout.

---

## 1. Pytanie badawcze

v0.25I pokazała, że centra mogą składać świadectwa peer-to-peer i wyłonić relacyjne zaufanie bez globalnego katalogu możliwych światów. Nadal jednak otrzymywały gotowy atlas afiniczny:

\[
x_j=M_{ij}x_i+b_{ij}.
\]

v0.25J pyta:

> Czy autonomiczne centra, które nie znają wcześniej ani macierzy \(M_{ij}\), ani przesunięcia \(b_{ij}\), potrafią samodzielnie odkryć wzajemne dekodery, sprawdzić je w obu kierunkach, skleić w atlas i urodzić wspólne centrum relacji bez absolutnego chartu nadrzędnego?

Dodatkowo sprawdzono, czy model potrafi odmówić narodzin atlasu, gdy:

- wspólne doświadczenia leżą wyłącznie na jednej prostej;
- tylko jedna strona narzuca dekoder;
- mapa interpoluje trening, lecz zawodzi na holdout;
- dwa kierunki są lokalnie poprawne, ale nie są wzajemnymi odwrotnościami;
- wszystkie lokalne linki są poprawne, lecz cykl ma niezerową holonomię;
- dekoder jest osobliwy;
- powtórzone zdarzenia próbują sztucznie zwiększyć rząd;
- zmienia się sama relacja i potrzebna jest nowa wersja dekodera.

---

## 2. Co zostało usunięte z nowej warstwy runtime

v0.25J nie dostaje:

```text
gotowych macierzy dekoderów
wspólnego globalnego układu współrzędnych
centralnego serwera tłumaczeń
jednostronnie narzuconej mapy odwrotnej
globalnego posterioru
listy poprawnych współczynników
oczekiwanego znaku wyznacznika
oczekiwanej holonomii
mapy docelowej używanej przez solver
```

Publiczne zdarzenie kalibracyjne zawiera tylko:

```text
event_id
physical_probe_id
initiator
source_center
target_center
source_point
target_point
physical_cost
epoch
root_digest
```

Nie zawiera prywatnego posterioru, prywatnego residualu ani globalnego stanu świata.

Dokładne mapy świata pozostają w sekcji `audit_only_true_links` i służą wyłącznie do generowania par odczytów oraz późniejszego zewnętrznego audytu. Funkcja wyznaczająca dekoder przyjmuje jedynie zbiór sparowanych zdarzeń i identyfikatory dwóch chartów.

---

## 3. Minimalne prawo narodzin dekodera

Dla dwóch chartów lokalnych przyjęto zamrożoną gramatykę afiniczną 2D:

\[
D_{i\to j}(x)=Mx+b,
\]

w której:

\[
M\in GL(2,\mathbb Q),
\qquad
b\in\mathbb Q^2.
\]

Dekoder ma sześć parametrów:

- cztery elementy macierzy \(M\);
- dwa elementy przesunięcia \(b\).

Każdy wspólny return:

\[
x_i^{(k)}\longleftrightarrow x_j^{(k)}
\]

wnosi dwa równania. Liczy się jednak nie sama liczba wiadomości, lecz rząd macierzy rozszerzonych kotwic:

\[
R=
\operatorname{rank}
\begin{bmatrix}
x_{i,1}^{(1)} & x_{i,2}^{(1)} & 1\\
\vdots & \vdots & \vdots\\
x_{i,1}^{(n)} & x_{i,2}^{(n)} & 1
\end{bmatrix}.
\]

Liczba nierozstrzygniętych parametrów wynosi:

\[
\boxed{
\operatorname{DOF}(R)=2(3-R)
}
\]

czyli:

\[
R=0\Rightarrow6,
\qquad
R=1\Rightarrow4,
\qquad
R=2\Rightarrow2,
\qquad
R=3\Rightarrow0.
\]

W każdej z sześciu kierunkowych rekonstrukcji scheduler uzyskał dokładnie:

```text
rząd:             1 → 2 → 3
stopnie swobody:  4 → 2 → 0
```

Po trzeciej afinicznie niezależnej kotwicy dekoder stał się jednoznaczny. Większa liczba komunikatów nie była konieczna do identyfikacji; pozostałe zdarzenia pełniły rolę treningowego testu zgodności oraz niezależnego holdout.

### Ważna granica

Wynik „trzy kotwice wystarczą” jest warunkowy na:

- wymiar równy dwa;
- afiniczność relacji;
- dokładne dopasowanie tożsamości wspólnych returnów;
- brak szumu w etapie identyfikacji.

Nie jest uniwersalnym twierdzeniem o dowolnym języku ani dowolnej relacji.

---

## 4. Scheduler wybiera niezależność, a nie częstotliwość

Dla każdego kierunku przygotowano pulę pięciu możliwych wspólnych returnów. Scheduler wybierał leksykograficznie:

1. największy przyrost rzędu afinicznego;
2. największe rozpięcie lokalnego simpleksu;
3. najniższy koszt fizyczny dopiero przy remisie.

W rezultacie w każdym kierunku wybrano trzy kotwice. Łączny koszt wybranych zdarzeń dla sześciu kierunków wyniósł:

\[
\frac{45}{2}.
\]

Najważniejsze nie jest jednak minimum tej konkretnej liczby, lecz reguła:

\[
\boxed{
\text{nowa wiadomość ma wartość tylko wtedy, gdy zmniejsza rodzinę dopuszczalnych translatorów}
}
\]

Powtarzane zdarzenia o tym samym `event_id` zostały wykryte i nie zwiększały rzędu.

---

## 5. Dekoder kierunkowy nie jest jeszcze relacją

Jedna strona może odtworzyć mapę:

\[
D_{A\to B}.
\]

Nie daje jej to prawa do wpisania mapy odwrotnej jako:

\[
D_{B\to A}=D_{A\to B}^{-1}.
\]

W bramce oba kierunki były rekonstruowane z **niezależnych rootów zdarzeń**:

\[
\mathcal E_{A\to B}\cap\mathcal E_{B\to A}=\varnothing.
\]

Dopiero potem sprawdzano:

\[
D_{B\to A}\circ D_{A\to B}=I_A,
\]

\[
D_{A\to B}\circ D_{B\to A}=I_B.
\]

Każdy link musiał dodatkowo przejść osobny holdout w obu kierunkach.

Pełny kontrakt narodzin linku miał więc postać:

\[
\boxed{
\begin{aligned}
&\operatorname{rank}_{aff}(A\to B)=3,\\
&\operatorname{rank}_{aff}(B\to A)=3,\\
&\mathcal E_{A\to B}\cap\mathcal E_{B\to A}=\varnothing,\\
&D_{B\to A}\circ D_{A\to B}=I_A,\\
&D_{A\to B}\circ D_{B\to A}=I_B,\\
&\operatorname{HOLDOUT}_{A\to B}=\operatorname{PASS},\\
&\operatorname{HOLDOUT}_{B\to A}=\operatorname{PASS},\\
&\det D_{A\to B}\neq0.
\end{aligned}
}
\]

W głównej kampanii urodziły się trzy relacyjne linki:

| Link | \(\det D\) | parzystość orientacji | wynik |
|---|---:|---:|---|
| `CENTER_A ↔ CENTER_B` | \(+1\) | \(+1\) | `CERTIFIED` |
| `CENTER_B ↔ CENTER_C` | \(-1\) | \(-1\) | `CERTIFIED` |
| `CENTER_C ↔ CENTER_A` | \(-1\) | \(-1\) | `CERTIFIED` |

Mapa odwracająca orientację nie została uznana za błąd. Znak wyznacznika jest metadanym transportu, a nie narzuconym globalnym standardem.

---

## 6. Wzajemność nie rozwiązuje wspólnej ślepoty

To najważniejszy negatywny wynik v0.25J.

Zbadano cztery dokładnie sparowane returny leżące na jednej prostej. Oba kierunki miały:

\[
R=2,
\qquad
\operatorname{DOF}=2.
\]

Skonstruowano dwie różne, odwracalne pary dekoderów, które:

- dokładnie pasowały do wszystkich danych w obu kierunkach;
- miały dokładne mapy odwrotne;
- różniły się działaniem na niewidzianym kierunku poprzecznym.

Czyli:

\[
D^{(1)}_{A\to B}\neq D^{(2)}_{A\to B},
\]

ale obie pary spełniały lokalny kontrakt wzajemności na zaobserwowanej prostej.

Werdykt kontroli:

```text
REFUSED_UNDERDETERMINED_SHARED_BLIND_AXIS
```

Najkrócej:

\[
\boxed{
\text{dwie strony mogą idealnie się tłumaczyć w obrębie wspólnego doświadczenia i nadal wspólnie nie znać osi, której nigdy nie przeżyły}
}
\]

To jest formalny odpowiednik wcześniejszego wyniku o wspólnej ślepocie wielu perspektyw. Liczba potwierdzeń i wzajemna zgoda nie zastępują niezależnego kierunku doświadczenia.

---

## 7. Narodziny atlasu bez chartu nadrzędnego

Po certyfikacji trzech linków powstał lokalny atlas:

\[
A\leftrightarrow B\leftrightarrow C\leftrightarrow A.
\]

Nie utworzono jednego globalnego wektora stanu ani nadrzędnego chartu. Atlas przechowuje wyłącznie lokalne mapy transportu i ich proweniencję.

Dla drogi:

\[
A\to B\to C
\]

uzyskano:

\[
D_{A\to C}^{path}
=
D_{B\to C}\circ D_{A\to B}.
\]

Była ona dokładnie równa niezależnie negocjowanemu linkowi bezpośredniemu:

\[
D_{A\to C}^{path}=D_{A\to C}^{direct}.
\]

Zgodność przetrwała trzy nieużywane wcześniej punkty holdout oraz transport ograniczonego świadka relacyjnego. Przykładowy strip:

\[
\frac14\leq q_A\leq\frac34
\]

po obu drogach dał w charcie \(C\):

\[
\frac54\leq(-q_C+p_C)\leq\frac74.
\]

Dopiero po takim teście stan atlasu zmienił się na:

```text
OPEN
```

---

## 8. Lokalna wzajemność nie gwarantuje globalnej koherencji

W głównej kampanii pełny cykl spełnił:

\[
D_{C\to A}\circ D_{B\to C}\circ D_{A\to B}=I_A.
\]

Holonomia miała dokładnie:

\[
M_{cycle}=I,
\qquad
b_{cycle}=0.
\]

W kontroli zmieniono jeden lokalny offset o:

\[
\Delta b=
\begin{pmatrix}
1/16\\
0
\end{pmatrix}.
\]

Każdy z trzech linków nadal przechodził:

- rekonstrukcję w obu kierunkach;
- dokładny roundtrip lokalny;
- własny holdout.

Mimo tego cykl pozostawiał:

\[
H_{ABC}=(I,\Delta b)\neq I.
\]

Werdykt:

```text
REFUSED_NONZERO_NEGOTIATED_ATLAS_HOLONOMY
```

Stąd:

\[
\boxed{
\text{lokalnie poprawne słowniki nie muszą składać się w jeden spójny świat}
}
\]

Holonomia jest residualem pomiędzy sposobami tłumaczenia. Nie należy jej ukrywać przez wybranie jednej uprzywilejowanej drogi.

---

## 9. Gauge: współczynniki dekodera nie są absolutne

Każdemu centrum nadano niezależny, odwracalny rechart:

\[
x_i'=G_i(x_i).
\]

Po ponownej negocjacji wszystkie współczynniki map uległy zmianie. Nowe dekodery spełniały jednak dokładnie:

\[
\boxed{
D_{i\to j}'
=
G_j\circ D_{i\to j}\circ G_i^{-1}
}
\]

Dla wszystkich trzech linków:

```text
forward_covariant_exact = True
reverse_covariant_exact = True
coefficients_changed = True
```

Jednocześnie nie zmieniły się:

- certyfikacja linków;
- dokładność roundtrip;
- zgodność holdout;
- płaskość cyklu;
- decyzja o narodzinach atlasu.

To prowadzi do ważnego uściślenia:

\[
\boxed{
\text{MRK nie odkrywa absolutnego języka; odkrywa prawo legalnego transportu pomiędzy językami}
}
\]

Inwariantami są relacyjne konsekwencje map, ich składanie i holonomia, nie pojedyncze współczynniki zapisane w jednym charcie.

---

## 10. Kontrole odmowy

### 10.1. Jednostronne narzucenie mapy

Pełny dekoder \(A\to B\) przy braku niezależnej rekonstrukcji \(B\to A\) dał:

```text
REVERSE_UNDERDETERMINED
```

Link nie powstał.

### 10.2. Interpolacja bez generalizacji

Obie mapy pasowały do treningu i były wzajemnymi odwrotnościami, lecz jeden niezależny holdout został przesunięty. Wynik:

```text
INDEPENDENT_HOLDOUT_FAILURE
```

### 10.3. Dwa dobre modele kierunkowe bez wzajemności

Każdy kierunek osobno przechodził swój trening i holdout, ale:

\[
D_{B\to A}\circ D_{A\to B}\neq I.
\]

Wynik:

```text
RECIPROCAL_ROUNDTRIP_MISMATCH
```

### 10.4. Dekoder osobliwy

Trzy niezależne kotwice źródłowe zostały złożone do jednego wymiaru docelowego. Wyznacznik wyniósł zero. Rekonstrukcja została odrzucona mimo rzędu kotwic równego trzy.

### 10.5. Powtarzane zdarzenia

Z siedmiu wejść tylko pięć miało unikalne identyfikatory. Dwa duplikaty zostały wykryte i nie kupiły dodatkowego rzędu.

---

## 11. Zmiana relacji otwiera wersję dekodera

Po certyfikacji linku \(A\leftrightarrow B\) przesunięcie relacji zmieniło się z:

\[
b_1=
\begin{pmatrix}
1/2\\
-1/4
\end{pmatrix}
\]

do:

\[
b_2=
\begin{pmatrix}
5/8\\
-1/4
\end{pmatrix}.
\]

Stary dekoder zawiódł na nowych holdoutach w obu kierunkach. Obie strony niezależnie zrekonstruowały nową, wzajemną parę. Wtedy wykonano:

```text
REOPEN_DECODER_VERSION
```

Stara mapa nie została skasowana. Przeszła do relacyjnego escrow jako wersja historyczna. Zaufanie do źródeł zostało zachowane, ponieważ zmianę potwierdziły obie orientacje relacji.

Kontrola jednostronna — nowy model tylko z jednego kierunku — nie mogła przepisać atlasu.

\[
\boxed{
\text{zmiana wspólnego języka nie musi oznaczać, że jedna ze stron stała się niewiarygodna}
}
\]

---

## 12. Konstytucja pamięci 3+1 po v0.25J

Stan zachowuje postać:

\[
\mathfrak X_i=
\left(
\mathsf P_i
\mid
M_i^\Omega,
M_i^{own},
M_i^{rel}
\right).
\]

W tej bramce:

### Perspektywa \(+1\)

\[
\mathsf P_i
=
\text{lokalny chart, strategia kalibracji, horyzont holdout i aktualna rodzina propozycji dekodera}.
\]

### Pamięć własna

\[
M_i^{own}
=
\text{lokalne kotwice, lokalne returny holdout i dekoder możliwy do niezależnej rekonstrukcji przez centrum}.
\]

### Pamięć relacyjna

\[
M_{ij}^{rel}
=
\text{nierozstrzygnięta rodzina dekoderów, dwustronne propozycje, holonomia, wersje i escrow REOPEN}.
\]

### Pamięć wspólna

\[
M^\Omega
=
\text{negocjowany germ atlasu: certyfikowane linki i zgodne złożenia dróg, bez globalnego chartu}.
\]

Dekoder nie należy więc całkowicie do \(A\) ani do \(B\). Jego właściwym nośnikiem jest relacja:

\[
\boxed{
D_{AB}\in M_{AB}^{rel}
}
\]

Po pełnej certyfikacji może stać się częścią wspólnej struktury transportu.

---

## 13. Związek z wcześniejszym rusztowaniem perspektyw

v0.25G–I pokazały, że różne perspektywy mogą wzajemnie redukować swoje ślepoty bez kopiowania prywatnego wnętrza.

v0.25J dodaje wcześniejszą warstwę:

> zanim świadectwo jednej perspektywy stanie się czytelne dla drugiej, sama relacja musi odkryć, co w ich lokalnych doświadczeniach jest przekładalne.

Przepływ ma teraz postać:

\[
\boxed{
\begin{aligned}
&\text{wspólne returny}\\
&\rightarrow\text{rodzina możliwych decoderów}\\
&\rightarrow\text{niezależne rekonstrukcje obu kierunków}\\
&\rightarrow\text{holdout i roundtrip}\\
&\rightarrow\text{lokalny link atlasu}\\
&\rightarrow\text{test holonomii}\\
&\rightarrow\text{wspólny germ transportu}.
\end{aligned}
}
\]

Najgłębszy obraz:

\[
\boxed{
\text{wspólny język nie musi być narzucony z góry; może być pamięcią stabilnych powrotów pomiędzy różnymi perspektywami}
}
\]

---

## 14. Związek z FLOW–RETURN–LIFT i złotą proporcją

v0.25J nie zmienia wcześniejszego operatora LIFT ani nie wyprowadza nowej stałej.

Jej rola znajduje się logicznie wcześniej. Aby dwa centra uznały, że obserwują ten sam zorientowany carry, muszą potrafić przetransportować go pomiędzy chartami bez utraty orientacji, przyszłości i proweniencji.

Dopiero wtedy legalny jest ciąg:

\[
\text{lokalny residual}
\rightarrow
\text{przetłumaczony świadek}
\rightarrow
\text{wspólny moduł relacyjny}
\rightarrow
\text{LIFT}.
\]

Złoty operator rzędu jednego pozostaje widmem minimalnego LIFT jednego pełnego carry. v0.25J zabezpiecza wcześniejsze pytanie:

> skąd wiadomo, że „jeden carry” rozpoznany z dwóch perspektyw jest tym samym obiektem relacyjnym, a nie podobnie nazwanymi współrzędnymi dwóch niezgodnych chartów?

Odpowiedzią jest negocjowany atlas, dwustronny holdout oraz zerowa holonomia.

---

## 15. Najważniejsze ograniczenia

Wynik jest warunkowy na:

- dokładną arytmetykę wymierną;
- lokalne charty 2D;
- zamrożoną gramatykę dekoderów afinicznych;
- znane dopasowanie tożsamości wspólnych returnów;
- synchroniczne epoki kalibracji;
- brak szumu i dryfu podczas pojedynczej kampanii identyfikacyjnej;
- skończoną sieć trzech centrów;
- zamrożony kontrakt: rząd, wzajemność, holdout i holonomia.

Nie wyprowadzono jeszcze:

- samej tożsamości wspólnego zdarzenia;
- wyboru klasy afinicznej spośród ogólniejszych modeli;
- lokalnych nieliniowych decoderów;
- sheafowej zgodności na częściowych nakładkach;
- negocjacji przy szumie, opóźnieniach i brakujących parach;
- asynchronicznego atlasu zmieniającego się podczas uczenia.

Bramka nie stanowi twierdzenia o języku naturalnym, psychologii, świadomości, fizyce ani zaufaniu społecznym.

---

# Konkluzja

v0.25J usuwa gotowy atlas z kernela i pokazuje, że w zamrożonej, dokładnej gramatyce 2D relacyjny język może narodzić się z doświadczeń samych centrów.

Najważniejsze są cztery wyniki:

\[
\boxed{
\text{trzy niekolinearne returny identyfikują kierunkowy decoder afiniczny}
}
\]

\[
\boxed{
\text{pełny link wymaga niezależnej rekonstrukcji przeciwnego kierunku i holdout}
}
\]

\[
\boxed{
\text{wzajemność nie usuwa wspólnej ślepej osi}
}
\]

\[
\boxed{
\text{spójny atlas jest określony przez transport i holonomię, nie przez absolutne współczynniki chartu}
}
\]

W jednym zdaniu:

\[
\boxed{
\textbf{relacja potrafi wyłonić własny translator wtedy, gdy obie strony niezależnie potwierdzają ten sam odwracalny transport, a wszystkie lokalne translatory składają się bez residualu wokół cyklu.}
}
\]

Największym pozostałym założeniem są teraz z góry dopasowane identyfikatory wspólnych returnów. Naturalna następna bramka to:

```text
MRK_ENDOGENOUS_SHARED_EVENT_CORRESPONDENCE
AND_LOCAL_NONLINEAR_DECODER_SHEAF_BIRTH_v0.25K
```

Jej zadaniem byłoby wspólne wyłonienie zarówno odpowiedzi na pytanie „które doświadczenia są tym samym zdarzeniem?”, jak i lokalnych decoderów działających tylko na częściowych nakładkach, bez zakładania jednej globalnej mapy afinicznej.
