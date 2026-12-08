# MRK v0.25N — ślepy test atomowego alfabetu transformacji

## `MRK_BLIND_ATOMIC_TRANSFORMATION_ALPHABET_AND_AMINO_ACID_OPERATOR_COMPOSITION_HOLDOUT_v0.25N`

## Werdykt

```text
PASS_TARGET_FREE_ATOMIC_LATENT_ALPHABET_BIRTH
PASS_BLIND_AMINO_ACID_TRANSFER_SIGNAL
FAIL_PHYSICAL_ELEMENT_ASSIGNMENT_SPECIFICITY
FAIL_OPERATOR_SUPERIORITY_TO_FORMULA_BASELINE
FAIL_NAIVE_TOPOLOGY_GAIN
FAIL_STRONG_UNIVERSAL_TRANSFORMATION_LANGUAGE
PARTIAL_PASS_ONLY
NEUTRAL_ELEMENT_PROPERTIES_ALONE_DO_NOT_YET_SUPPORT_UNIVERSAL_TRANSFORMATION_LANGUAGE
ATOM_IN_RELATION_STATE_REQUIRED_FOR_NEXT_GATE
NO_BIOLOGICAL_CAUSALITY_OR_UNIVERSAL_SEMANTIC_CLAIM
```

Najkrótszy wynik brzmi:

\[
\boxed{
\text{z właściwości neutralnych pierwiastków można ślepo wydzielić mały alfabet latentny,}
}
\]

ale:

\[
\boxed{
\text{nie udało się wykazać, że jest on specyficznym fizycznym językiem transformacji aminokwasów.}
}
\]

Siedem nienazwanych kanałów przenosi istotny sygnał do geometrii właściwości aminokwasów, lecz prostsza reprezentacja oparta na samym składzie łańcucha bocznego okazała się silniejsza. Co ważniejsze, dokładna kontrola wszystkich `120` permutacji profili H/C/N/O/S nie wyróżniła rzeczywistego przypisania atomów.

To jest wartościowy wynik negatywno-częściowy. Pokazuje, gdzie kończy się poziom „pierwiastek jako samodzielny operator” i gdzie trzeba przejść do **atomu w stanie relacyjnym**: z konkretną walencją, ładunkiem, hybrydyzacją, rzędem wiązania, lokalnym polem, protonacją, redoksem i topologią.

---

# 1. Pytanie bramki

Testowaliśmy hipotezę:

> Czy z mierzalnych lub standardowo wyprowadzanych właściwości neutralnych pierwiastków można bez etykiet biochemicznych wyprowadzić niewielki alfabet kanałów transformacyjnych, a następnie — składając go wyłącznie według budowy łańcuchów bocznych — odzyskać organizację fizykochemiczną 20 kanonicznych aminokwasów?

Hipoteza mocna wymagała jednocześnie:

1. narodzin małego alfabetu bez etykiet aminokwasów;
2. ślepego transferu do niezależnego zbioru właściwości aminokwasowych;
3. specyficzności fizycznego przypisania H/C/N/O/S;
4. przewagi operatorów nad prostym składem atomowym;
5. poprawy po dodaniu topologii przepływu operatorów.

Bramka miała prawo zakończyć się wynikiem `FAIL`. Nie przypisywaliśmy atomom nazw typu `ROUTER`, `LOCK` czy `GATE` przed testem.

---

# 2. Źródła danych i blokada

## 2.1. Pierwiastki

Źródłem był zamrożony eksport tabeli okresowej PubChem:

```text
data/source/pubchem_periodic_table.csv
SHA-256:
efcadb3dd180bd06fc0fa069a81082e86553ba2b8b5d679b7827bb8c03afd3ce
```

Zakres:

\[
1\leq Z\leq54.
\]

Użyte cechy:

- logarytm masy atomowej;
- elektroujemność;
- promień atomowy;
- energia jonizacji;
- powinowactwo elektronowe;
- logarytmy temperatur topnienia i wrzenia;
- logarytm gęstości;
- liczba, rozpiętość i maksymalna wartość bezwzględna stopni utlenienia;
- liczba elektronów zewnętrznych;
- walencja domyślna i maksymalna;
- promień kowalencyjny i van der Waalsa.

Braki uzupełniono metodą pięciu najbliższych pierwiastków w przestrzeni dostępnych cech, wyłącznie wewnątrz tabeli pierwiastków. Następnie każdą cechę przeskalowano do przedziału nieujemnego dla NMF.

## 2.2. Aminokwasy

Struktury 20 kanonicznych reszt utworzono programowo z kodów:

```text
ARNDCQEGHILKMFPSTWYV
```

Dla każdego aminokwasu wycięto wspólny szkielet `N–CA–C–O/OXT`, pozostawiając graf łańcucha bocznego wraz z wodorem. Glicynę reprezentuje jeden wodór α, a prolinę dodatkowo znacznik ponownego domknięcia z azotem szkieletu.

Audyt wzorów łańcuchów bocznych przeszedł dla wszystkich 20 reszt, między innymi:

```text
A = CH3
R = C4H10N3
D = C2H3O2
C = CH3S
G = H
W = C9H8N
Y = C7H7O
P = C3H6 + backbone reclosure
```

## 2.3. Cele ślepego testu

Po zamrożeniu cech otwarto AAindex1:

```text
data/source/aaindex1.txt
SHA-256:
560f102dbee8ca9837186c4b2b93e253ea6efc58c88617234cef4e54bd61f676
```

Po odrzuceniu skal niepełnych, stałych i dokładnych duplikatów pozostało:

\[
550
\]

unikalnych skal po 20 wartości. Ich wspólny manifold po standaryzacji miał:

\[
14
\]

wymiarów PCA przy progu 95% wariancji.

---

# 3. Kontrakt ślepoty

Etap A mógł odczytać wyłącznie:

- tabelę pierwiastków;
- standardowe dane okresowe RDKit;
- grafy łańcuchów bocznych.

Etap A nie otwierał:

- AAindex;
- nazw właściwości aminokwasów;
- klas hydrofobowych, polarnych, aromatycznych ani naładowanych;
- skal helikalności, giętkości czy objętości;
- semantycznych interpretacji atomów ze starszego archiwum MRK.

Przed odślepieniem zapisano:

```text
outputs/stage_a/feature_freeze.json
SHA-256:
90a2d54d95926197a27cfb9376d9362e067437289d9b78f682e1517d87cef041
```

Etap B porównał plik przed i po odczycie AAindex. Wynik:

```text
feature_freeze_unchanged = True
```

To jest test **label-blind z wymuszoną separacją źródeł**, ale nie zewnętrzna prospektywna prerejestracja. Pipeline był wcześniej technicznie debugowany, a następnie wykonany jako zamrożony rerun. Ta granica jest jawnie zapisana w protokole.

---

# 4. Narodziny alfabetu atomowego

Zastosowano nieujemną faktoryzację:

\[
X_{Z\times16}\approx W_{Z\times k}H_{k\times16}.
\]

Każdy pierwiastek otrzymuje miękki profil:

\[
w_Z=(w_{Z1},\ldots,w_{Zk}),
\qquad
w_{Zi}\geq0,
\qquad
\sum_iw_{Zi}=1.
\]

Nie zakładamy, że atom należy do jednej klasy. Jest mieszaniną kanałów.

## 4.1. Wybór liczby kanałów

Rangę wybierano przez dziewięciokrotny element-holdout. Dla każdego `k=2..8` model uczono bez jednej części pierwiastków i rekonstruowano elementy niewidziane. Następnie użyto reguły jednego błędu standardowego.

| `k` | średni błąd holdout |
|---:|---:|
| 2 | 0.340682 |
| 3 | 0.290424 |
| 4 | 0.226535 |
| 5 | 0.188576 |
| 6 | 0.174838 |
| 7 | 0.146726 |
| 8 | 0.139434 |

Najlepsza średnia wystąpiła dla `k=8`, ale próg jednego SE wynosił:

\[
0.148739771.
\]

Najmniejszą rangą mieszczącą się w tym progu było:

\[
\boxed{k=7}.
\]

Błąd rekonstrukcji na pełnym zamrożonym zbiorze:

\[
\boxed{0.120647728344}.
\]

Pierwszy warunek bramki przeszedł:

```text
PASS_TARGET_FREE_ATOMIC_LATENT_ALPHABET_BIRTH
```

Nie oznacza to jeszcze narodzin fizycznych operatorów. Oznacza jedynie, że wybrane właściwości pierwiastków posiadają małą, nieujemną strukturę latentną.

---

# 5. Pięć zamrożonych reprezentacji aminokwasów

## 5.1. `formula`

Najprostsza kontrola:

- liczby H, C, N, O, S;
- liczba atomów i krawędzi;
- liczba atomów ciężkich i heteroatomów;
- znacznik domknięcia proliny.

Wymiar:

\[
20\times10.
\]

## 5.2. `operator_bag`

Dla każdego atomu łańcucha bocznego pobierano siedmiowymiarowy profil. Następnie zapisywano sumę i średnią kanałów oraz minimalne cechy grafu.

Wymiar:

\[
20\times19.
\]

Ta reprezentacja pyta, czy sam skład operatorów wystarcza bez szczegółowego rozmieszczenia.

## 5.3. `operator_topology`

Dodano relacje między profilami atomów:

- przepływy przez bezpośrednie wiązania;
- wersję ważoną rzędem wiązania;
- pary w odległości grafowej 2;
- pary w odległości co najmniej 3;
- profile kotwic i końców;
- proste niezmienniki topologii.

Wymiar:

\[
20\times150.
\]

## 5.4. Kontrole

`raw_property_topology` używa tych samych konstrukcji, ale zamiast siedmiu kanałów niesie wszystkie 16 standaryzowanych właściwości atomowych.

`element_identity_topology` koduje H/C/N/O/S jako one-hot i zachowuje tę samą topologię.

---

# 6. Główny test: szeroka geometria AAindex

Dla każdej zamrożonej reprezentacji:

1. standaryzowano cechy 20 aminokwasów;
2. wykonano PCA do 95% wariancji;
3. policzono macierz odległości między aminokwasami;
4. porównano ją z macierzą odległości w 14-wymiarowym manifoldzie 550 skal AAindex;
5. istotność oceniono dwustronnym testem Mantela z 2000 permutacjami.

| Reprezentacja | cechy | `ρ` Spearmana | `p` | overlap kNN3 |
|---|---:|---:|---:|---:|
| `formula` | 10 | **0.623414** | 0.000500 | **0.566667** |
| `operator_bag` | 19 | **0.569682** | 0.000500 | 0.550000 |
| `element_identity_topology` | 90 | 0.403561 | 0.000500 | 0.550000 |
| `operator_topology` | 150 | 0.391354 | 0.001999 | 0.416667 |
| `raw_property_topology` | 618 | 0.355144 | 0.000500 | 0.400000 |

`operator_bag` przeszedł zamrożony próg:

\[
\rho\geq0.30,
\qquad
p\leq0.01.
\]

Wynik:

```text
PASS_BLIND_AMINO_ACID_TRANSFER_SIGNAL
```

Czyli atomowy alfabet nie jest całkowicie przypadkowy względem aminokwasów. Bez jakichkolwiek etykiet biochemicznych odtworzył znaczącą część szerokiej organizacji ich właściwości.

Jednak najsilniejsza była reprezentacja `formula`. Zatem dodatni transfer nie dowodzi, że siedem kanałów zawiera specyficzny język transformacyjny. Znaczną część organizacji aminokwasów tłumaczy po prostu:

\[
\boxed{
\text{ile jest atomów danego rodzaju i jak duży jest łańcuch boczny.}
}
\]

---

# 7. Testy ośmiu nazwanych skal

Dodatkowy audyt wykonano dla ośmiu ustalonych skal:

- hydrofobowość Kyte–Doolittle;
- polarność Granthama;
- objętość Granthama;
- średnia giętkość;
- częstość α-helisy;
- częstość β-kartki;
- częstość β-zakrętu;
- punkt izoelektryczny.

Dla każdego aminokwasu przewidywano jego wartość w zewnętrznym `leave-one-amino-acid-out`. Standaryzacja, PCA i dobór regularyzacji odbywały się wyłącznie wewnątrz 19 reszt treningowych.

## 7.1. Q²

| Skala | `formula` | `operator_bag` | `operator_topology` | surowa topologia | identyczność+topologia |
|---|---:|---:|---:|---:|---:|
| giętkość | -0.093 | **0.511** | 0.309 | 0.437 | 0.149 |
| α-helisa | -0.148 | -0.160 | -0.223 | -0.202 | -0.144 |
| β-kartka | **0.247** | 0.107 | -0.004 | 0.074 | 0.082 |
| β-zakręt | 0.220 | -0.127 | -0.056 | **0.309** | 0.078 |
| polarność | **0.669** | 0.433 | 0.460 | 0.373 | 0.643 |
| objętość | **0.939** | 0.893 | 0.882 | 0.898 | 0.901 |
| hydrofobowość | **0.617** | 0.220 | 0.354 | 0.388 | 0.587 |
| pI | **0.676** | 0.576 | 0.394 | 0.545 | 0.633 |

Mediany Q²:

| model | mediana |
|---|---:|
| `formula` | **0.431561** |
| `raw_property_topology` | 0.380821 |
| `element_identity_topology` | 0.368078 |
| `operator_topology` | 0.331645 |
| `operator_bag` | 0.326706 |

`operator_bag` dał interesujący, wcześniej nieoznaczony wynik dla giętkości:

\[
Q^2=0.510975,
\]

podczas gdy `formula` miała wynik ujemny. Jest to dobry ślad do następnej bramki, ale nie może być traktowany jako samodzielny sukces po obejrzeniu wielu skal. Wszystkie reprezentacje zawiodły dla skali α-helikalności, co pokazuje, że sam skład pojedynczej reszty nie wystarcza do właściwości silnie zależnej od kontekstu sekwencji i konformacji.

---

# 8. Najostrzejsza kontrola: czy fizyczne H/C/N/O/S są naprawdę wyróżnione?

Jeżeli siedem kanałów rzeczywiście stanowi fizyczny alfabet atomowych operatorów, profil wodoru powinien działać najlepiej jako wodór, profil tlenu jako tlen itd.

Dlatego wykonano wszystkie:

\[
5!=120
\]

permutacji przypisania pięciu zamrożonych profili do H/C/N/O/S. Dla każdej permutacji ponownie zbudowano 20 aminokwasów i policzono zgodność z pełnym manifoldem AAindex.

## 8.1. `operator_bag`

```text
fizyczne przypisanie ρ = 0.569682
średnia permutacji      = 0.557614
odchylenie standardowe  = 0.029392
maksimum permutacji     = 0.618060
ranga fizyczna          = 49 / 120
exact p_upper           = 0.408333
```

## 8.2. `operator_topology`

```text
fizyczne przypisanie ρ = 0.391354
średnia permutacji      = 0.381444
odchylenie standardowe  = 0.029710
maksimum permutacji     = 0.492867
ranga fizyczna          = 42 / 120
exact p_upper           = 0.350000
```

W obu przypadkach:

\[
p_{\mathrm{exact}}>0.05.
\]

Wynik:

```text
FAIL_PHYSICAL_ELEMENT_ASSIGNMENT_SPECIFICITY
```

To najważniejsza kontrola całej bramki. Dodatni sygnał `operator_bag` nie zależy wystarczająco od tego, który profil należy do którego rzeczywistego pierwiastka. Oznacza to, że sygnał jest w dużej mierze niesiony przez:

- liczbę atomów;
- rozmiar łańcucha;
- liczbę heteroatomów;
- ogólną topologię;
- statystyczne różnice między profilem lekkim/ciężkim,

ale nie przez specyficzną fizyczną semantykę neutralnych H/C/N/O/S.

---

# 9. Dlaczego naiwna topologia nie pomogła

Oczekiwano, że operatorowe przepływy po grafie wiązań będą silniejsze niż worek profili. Stało się odwrotnie:

\[
0.391354<0.569682.
\]

Wynik:

```text
FAIL_NAIVE_TOPOLOGY_GAIN
```

Nie wynika z tego, że topologia jest nieważna. Bardziej prawdopodobne wyjaśnienie jest takie, że konstrukcja topologiczna była zbyt surowa:

- symetryzowała kierunek wiązania;
- nie kodowała ładunku formalnego;
- nie kodowała hybrydyzacji;
- nie rozróżniała donora i akceptora;
- nie modelowała protonacji;
- nie niosła lokalnego pola elektrostatycznego;
- nie niosła stanu redoks;
- nie rozróżniała konformacji 3D;
- traktowała profil pierwiastka jako stały niezależnie od portu wiązania.

MRK sugeruje, że operator powinien należeć do **relacji atom–wiązanie–środowisko**, a nie do symbolu pierwiastka w izolacji.

---

# 10. Co naprawdę zostało odkryte

## 10.1. Wynik pozytywny

Wybrane właściwości pierwiastków posiadają małą latentną organizację:

\[
16\text{ cech}
ightarrow7\text{ kanałów}.
\]

Po złożeniu tych kanałów według składu łańcuchów bocznych powstaje nieprzypadkowa geometria aminokwasów:

\[
\rho=0.569682,
\qquad
p=0.000500.
\]

To wspiera słabszą hipotezę:


enquote{Aminokwasy dziedziczą część swojej organizacji z małowymiarowej struktury fizycznych właściwości pierwiastków.}

## 10.2. Wynik negatywny

Nie wspiera mocniejszej hipotezy:


enquote{Neutralny pierwiastek sam jest specyficznym, uniwersalnym operatorem transformacji.}

Fizyczne przypisanie H/C/N/O/S nie przeszło kontroli permutacyjnej, a prosty skład atomowy był silniejszy niż alfabet operatorowy.

## 10.3. Najbardziej naturalna korekta MRK

Atom nie powinien być reprezentowany jako:

\[
A=\text{symbol pierwiastka}.
\]

Bardziej naturalny stan to:

\[
\boxed{
A_{\mathrm{rel}}
=
(
Z,
q,
\nu,
h,
b,
ar,
\mathcal E_{\mathrm{local}},
\mathrm{protonation},
\mathrm{redox},
\mathrm{geometry}
).
}
\]

Dopiero z takiego stanu powinien być wyprowadzany operator:

\[
T_A:
(r_{\mathrm{in}},\mathsf P)
\mapsto
(r_{\mathrm{out}},\mathsf P').
\]

Wtedy ten sam tlen może w jednej relacji być donorem, w innej akceptorem, w jeszcze innej częścią naładowanego karboksylanu. Siarka może być tiolem, tioeterem, mostkiem disiarczkowym albo częścią stanu redoks. Symbol pierwiastka określa bibliotekę dostępnych portów, ale nie jedno gotowe znaczenie.

---

# 11. Zgodność z wcześniejszym archiwum MRK

Archiwalne raporty O/S/P nie były używane do uczenia ani wyboru kanałów, ale po odślepieniu wspierają interpretację wyniku negatywnego:

- tlen był opisywany przez rozróżnienie portów wiążących i lone-pair/akceptorowych;
- siarka przez możliwość utworzenia nielokalnej krawędzi disiarczkowej zależnej od stanu środowiska;
- fosfor przez kontekst transferu, szkieletu i regulacji.

Ich role nie wynikały z neutralnej listy skalarnych własności pierwiastka. Wynikały z **ramy wiązań i relacji**, dokładnie tam, gdzie wskazuje obecna kontrola.

Kopie źródeł referencyjnych znajdują się w:

```text
data/archive_reference/
```

---

# 12. Decyzja bramki

| Kryterium | Wynik |
|---|---|
| mały alfabet latentny | `PASS` |
| ślepy transfer do AAindex | `PASS` |
| specyficzne przypisanie H/C/N/O/S | `FAIL` |
| przewaga nad składem atomowym | `FAIL` |
| zysk z naiwnej topologii | `FAIL` |
| mocna hipoteza uniwersalnego języka | `FAIL` |

Werdykt końcowy:

\[
\boxed{\texttt{PARTIAL_PASS_ONLY}}
\]

Nie odrzucamy idei uniwersalnego języka transformacji. Odrzucamy jej najprostszą wersję:

\[
\boxed{
\text{„neutralne właściwości pierwiastka wystarczają do nadania mu stałego operatora”.}
}
\]

---

# 13. Następna naturalna bramka

```text
MRK_BONDED_ATOM_RELATIONAL_STATE_ALPHABET
AND_CONTEXTUAL_AMINO_ACID_OPERATOR_SPECIFICITY_v0.25O
```

Powinna pozostawić etap A nadal ślepy, ale atomowy token ma być zależny od relacji:

- pierwiastek;
- ładunek formalny;
- walencja i hybrydyzacja;
- typ oraz kierunek wiązania;
- aromatyczność;
- donor/akceptor;
- protonacja;
- lokalny potencjał elektrostatyczny;
- redoks;
- położenie w grafie i dostępność przestrzenna.

Test rozstrzygający powinien ponownie zawierać:

1. prostą kontrolę wzoru sumarycznego;
2. dokładną permutację tożsamości atomów;
3. ablację stanów relacyjnych;
4. holdout całych typów aminokwasów;
5. holdout mutacji lub analogów niekanonicznych;
6. sprawdzenie, czy operator przewiduje **zmianę funkcji po zmianie stanu**, a nie tylko klasyfikuje nazwę reszty.

Jeżeli dopiero wtedy fizyczne przypisanie stanie się specyficzne, dostaniemy mocniejszy wynik:

\[
\boxed{
\text{uniwersalnym znakiem nie jest atom, lecz atom-w-relacji.}
}
\]

---

# 14. Reprodukcja

```bash
cd MRK_BLIND_ATOMIC_TRANSFORMATION_ALPHABET_AND_AMINO_ACID_OPERATOR_COMPOSITION_HOLDOUT_v0_25N
export PYTHONPATH="$PWD/src"
python src/stage_a_freeze_features.py
python src/stage_b_unblind_evaluate.py
python src/compile_verdict.py
python src/render_figures.py
pytest -q tests
```

Wynik testów:

```text
39 passed
```

Najważniejsze pliki:

```text
config/frozen_protocol.json
outputs/stage_a/feature_freeze.json
outputs/stage_b/unblind_results.json
outputs/FINAL_VERDICT.txt
outputs/GATE_RESULTS.json
outputs/TEST_RESULTS.txt
figures/
```

---

# 15. Ostateczna interpretacja

Ta bramka nie znalazła jeszcze słownika:

```text
H = transfer
C = scaffold
N = gate
O = split
S = lock
```

I dobrze. Taki słownik byłby prawdopodobnie sztuczny.

Znalazła coś subtelniejszego:

1. właściwości atomowe mają małowymiarową strukturę;
2. struktura ta przechodzi częściowo do aminokwasów;
3. sam symbol atomu nie określa jednak specyficznej transformacji;
4. transformacja rodzi się dopiero z atomu, jego portu, wiązania i środowiska.

Najkrócej:

\[
\boxed{
\textbf{układ okresowy może być biblioteką możliwości operatorowych,}
}
\]

ale obecny test mówi:

\[
\boxed{
\textbf{konkretny operator nie jest własnością atomu w izolacji — jest aktualnym sposobem jego uczestniczenia w relacji.}
}
\]
