# MRK_ENDOGENOUS_MULTIPERSPECTIVE_PARTICIPANT_GRAPH_AND_ATOMIC_HOLONOMY_INVARIANT_v0.26C

## Raport główny

**Data zamrożenia:** 2026-08-22  
**Źródło:** syntetyczny atlas Mini Hilbert–Pólya odziedziczony z v0.26B  
**Zakres:** odkrywanie grafu bez zadanego okresu, transport między czterema perspektywami, holonomia zamkniętej drogi, ślepy audyt atomowy

```text
PARTIAL_PASS_ENDOGENOUS_GRAPH_AND_HOLONOMY_ATOM_CANDIDATE_ONLY
STRUCTURAL_CHECKS=11/13

PASS_TARGET_FREE_ENDOGENOUS_EDGE_DISCOVERY
PASS_NO_FIXED_SPIRAL_PERIOD_REQUIRED
PASS_ENDOGENOUS_THREE_AXIS_TANGENT_SELECTION
PASS_NONTRIVIAL_CLOSED_PATH_HOLONOMY
PASS_RECIPROCAL_ORIENTATION_BASEPOINT_AND_SO3
PASS_LOCAL_GAUGE_INVARIANCE
PASS_GRAPH_RELABEL_INVARIANCE
PASS_PERSPECTIVE_ORDER_MEMORY
PASS_HOLDOUT_HOLONOMY_DISTRIBUTION_STABILITY

FAIL_PHYSICAL_ATOMIC_SHELL_SPECIFICITY
FAIL_CONSECUTIVE_ATOMIC_NUMBER_PATH_ENRICHMENT

NO_PHYSICAL_ATOM_OR_RH_IDENTITY_CLAIM
```

---

# 1. Pytanie bramki

W v0.26B relacje uczestnika były jeszcze zadane przez pozycje:

\[
n-1,\quad n+1,\quad n-p,\quad n+p.
\]

Działało to jako ABI transportu tożsamości, ale nadal zawierało założenie o kształcie spirali.

v0.26C usuwa to założenie i pyta:

> Czy krawędzie wielowymiarowego grafu uczestników mogą zostać odnalezione wyłącznie przez zgodność kilku perspektyw, a następnie czy zamknięta droga przez te perspektywy tworzy niezmiennik mogący pełnić rolę „atomu” relacyjnego?

Dopiero po całkowitym zamrożeniu grafu oraz holonomii sprawdzono, czy taki niezmiennik jest specyficzny dla znanych domknięć atomowych i kolejnych liczb `Z`.

---

# 2. Dane i rozdział protokołu

| Rola | Adresy `start_a` |
|---|---:|
| uczenie translatorów `K→K1` | 2–8001 |
| wybór grafu i rzędu stycznego | 8002–12000 |
| niezależna walidacja | 12001–16000 |
| zamrożony holdout | 20001–24000 |

Informacja atomowa nie uczestniczyła w:

- wyborze sąsiadów;
- wyborze liczby sąsiadów;
- wyborze progu koherencji;
- wyborze rzędu lokalnej przestrzeni stycznej;
- konstrukcji transportu;
- konstrukcji holonomii;
- wyborze kolejności podstawowej pętli.

---

# 3. Endogeniczny graf uczestników

Każdy uczestnik otrzymał cztery obrazy:

\[
\widetilde X_1(n),
\widetilde X_2(n),
\widetilde X_3(n),
\widetilde X_4(n),
\]

przeniesione do wspólnego odziedziczonego chartu.

Wspólny odczyt:

\[
Y(n)=\mathcal N[
\widetilde X_1(n)\oplus
\widetilde X_2(n)\oplus
\widetilde X_3(n)\oplus
\widetilde X_4(n)].
\]

Kandydacka krawędź musiała spełniać dwa warunki:

1. uczestnicy są wzajemnymi sąsiadami w `kNN`;
2. ich odległość nie zmienia się nadmiernie pomiędzy czterema perspektywami.

Dla odległości:

\[
d_K(i,j)=1-\langle \widetilde X_K(i),\widetilde X_K(j)\rangle
\]

wymagano:

\[
\operatorname{CV}(d_1,d_2,d_3,d_4)\leq\tau.
\]

Zamrożona reguła kalibracyjna wybrała:

\[
\boxed{k=24,\qquad\tau=0.70.}
\]

Nie były to najlepsze parametry według celu atomowego. Były najmniejszym kandydatem, który bez targetu utworzył wystarczająco spójny i niezbyt gęsty graf.

## Wynik holdoutu

| Metryka | Wynik |
|---|---:|
| liczba uczestników | 4000 |
| liczba krawędzi | **17 329** |
| udział największej składowej | **97.65%** |
| średni stopień | **8.6645** |
| mediana stopnia | **8** |
| węzły o stopniu ≥3 | **87.025%** |
| niezależne cykle grafu | **13 417** |

Graf przeżył dokładny test relabelingu:

```text
Jaccard po dowolnej permutacji identyfikatorów = 1.0
symetryczna różnica krawędzi                  = 0
```

To znaczy, że nazwa `n` nie definiuje relacji.

---

# 4. Nie ma jednego okresu spirali

Odkryte krawędzie obejmowały:

\[
\boxed{3549}
\]

różnych bezwzględnych przesunięć adresu.

| Rodzaj krawędzi | Udział |
|---|---:|
| `|Δn|=1` | 2.7007% |
| `|Δn|=8` | 0.1096% |
| `|Δn|∈{1,8}` | **2.8103%** |

Mediana:

\[
\boxed{|\Delta n|=1103.}
\]

Kwantyle:

\[
q_{0.10}=104,
\qquad
q_{0.90}=2734.
\]

Najważniejszy wynik:

\[
\boxed{
\text{spójna relacja uczestników nie jest redukowalna do jednego sąsiedztwa liczbowego ani jednego okresu spirali.}
}
\]

Osiem rodzin RH pozostaje ważną inspiracją dla architektury `wspólny spine + lokalny residual`, ale ta bramka nie potrzebowała ośmiu z góry zadanych klas krawędzi.

---

# 5. Z danych wyłoniły się trzy osie

Każdy lokalny graf został najpierw opisany w sześciowymiarowej przestrzeni regularizującej. Następnie mierzono, ile osi potrzeba do zachowania lokalnej zmienności relacji.

| Rząd | Mediana wyjaśnionej wariancji | q10 |
|---:|---:|---:|
| 1 | 0.5714 | 0.4261 |
| 2 | 0.8195 | 0.6962 |
| **3** | **0.9320** | **0.8506** |
| 4 | 0.9801 | 0.9365 |
| 5 | 0.9970 | 0.9810 |

Zamrożony warunek brzmiał:

\[
\operatorname{median}(EV_r)\geq0.90,
\qquad
q_{0.10}(EV_r)\geq0.80.
\]

Najmniejszym rozwiązaniem było:

\[
\boxed{r=3.}
\]

Trzy osie nie zostały więc wpisane jako skutek obrazu spirali. W tej reprezentacji zostały wybrane przez lokalną geometrię uczestników.

---

# 6. Zamknięta droga przez perspektywy

Dla odkrytej relacji `i—j` i dwóch perspektyw `K,L` zbudowano pętlę:

\[
(i,K)
\to(j,K)
\to(j,L)
\to(i,L)
\to(i,K).
\]

Jej holonomia:

\[
H_{ij}^{K,L}
=
\left(A_i^{K\to L}\right)^T
\left(Q_{i\to j}^{L}\right)^T
A_j^{K\to L}
Q_{i\to j}^{K}.
\]

Pełna pętla czterech perspektyw miała postać:

\[
(i,K_1)
\to(j,K_1)
\to(j,K_2)
\to(j,K_3)
\to(j,K_4)
\to(i,K_4)
\to(i,K_3)
\to(i,K_2)
\to(i,K_1).
\]

Podstawowym niezmiennikiem była klasa sprzężenia `H`, w `SO(3)` reprezentowana przez kąt:

\[
\chi(H)=
\arccos
\left(
\frac{\operatorname{tr}H-1}{2}
\right).
\]

## Wynik holdoutu — plaquette dwóch perspektyw

| Kwantyl | Kąt [rad] |
|---|---:|
| minimum | 0.00661 |
| q10 | 0.67165 |
| mediana | **1.75214** |
| q90 | 2.86397 |
| maksimum | 3.14141 |

## Pełna pętla czterech perspektyw

| Kwantyl | Kąt [rad] |
|---|---:|
| minimum | 0.09925 |
| q10 | 1.17469 |
| mediana | **2.24747** |
| q90 | 2.97372 |
| maksimum | 3.14148 |

Po sztucznym utożsamieniu wszystkich czterech perspektyw:

\[
\operatorname{median}\chi=0.
\]

Nietrywialna holonomia nie jest więc skutkiem samego roundtripu. Powstaje z różnicy pomiędzy perspektywami.

---

# 7. Dlaczego jest to rzeczywisty niezmiennik

## Odwrócenie kierunku

Droga odwrotna dawała:

\[
H_{\gamma^{-1}}=H_\gamma^{-1}=H_\gamma^T.
\]

Największy błąd:

\[
<6\cdot10^{-16}.
\]

## Zmiana punktu startowego

Przesunięcie początku tej samej pętli daje macierz sprzężoną:

\[
H' = GHG^{-1}.
\]

Największy błąd śladu:

\[
<9\cdot10^{-16}.
\]

## Lokalny gauge

Każdy uczestnik w każdej perspektywie otrzymał niezależny losowy obrót lokalnej ramy.

Maksymalna zmiana kąta:

\[
4.14\cdot10^{-13}
\]

dla plaquette oraz:

\[
8.04\cdot10^{-14}
\]

dla pełnej pętli.

## `SO(3)`

Maksymalna odchyłka wyznacznika holonomii od jedności była mniejsza od progu `10⁻¹⁰`.

Dlatego:

\[
\boxed{
[H_\gamma]
\text{ jest rzeczywistym niezmiennikiem zamkniętej drogi, a nie współrzędną wybranej reprezentacji.}
}
\]

---

# 8. Kolejność perspektyw pozostaje pamięcią

Porównano drogi:

\[
K_1\to K_2\to K_3\to K_4
\]

oraz:

\[
K_1\to K_3\to K_2\to K_4.
\]

Mediana bezwzględnej zmiany kąta przekroczyła zamrożony próg `0.10 rad`.

Wniosek:

\[
\boxed{
\text{zamknięcie nie kasuje historii kolejności zmian perspektywy.}
}
\]

Holonomia jest skompresowaną pamięcią drogi.

---

# 9. Stabilność na nowych zakresach

Mediany kąta plaquette:

| Zakres | Mediana [rad] |
|---|---:|
| kalibracja | 1.77140 |
| walidacja | 1.75780 |
| holdout | 1.75214 |

Największa różnica median:

\[
\boxed{0.01926\ \mathrm{rad}.}
\]

Odległości Wassersteina pomiędzy pełnymi rozkładami wyniosły:

\[
0.00995,
\quad
0.00816,
\quad
0.00458.
\]

To znaczy, że niezmiennik nie jest lokalnym artefaktem jednego zakresu adresów.

---

# 10. Co może znaczyć „atom” w tym modelu

Najbardziej naturalnym obiektem nie jest pojedynczy adres `n` ani pojedynczy profil.

Dla uczestnika `i` powstaje podpis:

\[
\boxed{
\mathcal A_i=
\left(
\overline\chi_i^{12},
\overline\chi_i^{13},
\overline\chi_i^{14},
\overline\chi_i^{23},
\overline\chi_i^{24},
\overline\chi_i^{34},
\overline\chi_i^{1234}
\right).
}
\]

To jest zestaw klas zamkniętych dróg dostępnych z aktualnego uczestnika.

Taki obiekt:

- przeżywa zmianę nazw;
- przeżywa lokalną zmianę bazy;
- przeżywa odwrócenie drogi;
- nie zależy od jednego okresu spirali;
- istnieje tylko dzięki kilku zgodnym perspektywom.

W tym ściśle strukturalnym sensie:

\[
\boxed{
\text{„atom” może być niezmiennikiem zamkniętego przejścia przez kilka perspektyw.}
}
\]

Ale słowo „atom” nie zostało jeszcze połączone z pierwiastkiem chemicznym.

---

# 11. Ślepy audyt fizycznej atomowości

## 11.1. Domknięcia powłok

Po zamrożeniu całej architektury wybrano górny decyl uczestników o największym kącie pełnej pętli. Następnie sprawdzono wzorzec:

\[
2,10,18,36,54,86,118
\]

wobec wszystkich 118 translacji cyklicznych.

Wynik:

```text
ranga właściwego przesunięcia = 8 / 118
p translacyjne               = 0.06780
najlepsze przesunięcie       = 1
zysk względem całego zbioru  = 0.00134
```

Prawdziwe domknięcia znalazły się stosunkowo wysoko, ale nie przeszły zamrożonego progu:

\[
p<0.05,
\qquad
\operatorname{rank}\leq5.
\]

## 11.2. Kolejne liczby `Z`

Najdłuższa ścieżka w odkrytym grafie miała postać:

\[
8\to9\to10\to11\to12\to13
\]

i długość:

\[
6.
\]

Jednak w permutacjach:

\[
\operatorname{median}_{null}=8,
\qquad
\max_{null}=10,
\qquad
p=1.0.
\]

Graf nie wzbogacał kolejnych liczb atomowych.

## Werdykt atomowy

\[
\boxed{
\textbf{Powstał poprawny atomopodobny niezmiennik relacyjny, ale nie został on zidentyfikowany z fizycznym atomem.}
}
\]

---

# 12. Najważniejsze rozstrzygnięcie

v0.26B pokazała:

> tożsamość lepiej przenosi relacyjny pakiet niż liczba `n`.

v0.26C dodaje:

> jeszcze głębszą tożsamością nie jest sam pakiet lokalny, lecz klasa tego, co pozostaje po zamkniętej drodze przez kilka zgodnych perspektyw.

Czyli:

\[
\boxed{
\text{adres}
\rightarrow
\text{relacyjne sąsiedztwo}
\rightarrow
\text{zamknięta droga}
\rightarrow
\text{holonomiczny niezmiennik}.
}
\]

To jest realny postęp modelu.

Jednocześnie negatywny wynik atomowy mówi coś ważnego: obecny syntetyczny atlas posiada wystarczającą geometrię do tworzenia niezmienników, ale nie posiada jeszcze właściwego fizycznego powiązania pomiędzy tym niezmiennikiem a liczbą atomową.

# Najkrótszy wynik

\[
\boxed{
\textbf{Krawędzie mogą zostać odkryte bez spirali zadanej z góry.}
}
\]

\[
\boxed{
\textbf{Trzy lokalne osie zostały wybrane endogenicznie.}
}
\]

\[
\boxed{
\textbf{Zamknięta droga przez uczestników i perspektywy ma stabilną holonomię.}
}
\]

\[
\boxed{
\textbf{Holonomia jest atomopodobnym tokenem strukturalnym.}
}
\]

\[
\boxed{
\textbf{Nie jest jeszcze tokenem fizycznego atomu.}
}
\]

Najbardziej naturalny następny test powinien przestać pytać, czy sama geometria MHP „zna `Z`”. Powinien dołączyć mierzalny pakiet atomowy — energię, widmo, konfigurację elektronową i odpowiedź na perturbację — a następnie sprawdzić, czy ten sam holonomiczny niezmiennik wiąże kilka ich reprezentacji bez etykiety pierwiastka.
