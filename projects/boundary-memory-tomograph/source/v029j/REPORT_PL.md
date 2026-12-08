# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

## 1. Pytanie bramki

Rodzic v0.29I znał, które porty należą do rodzin A i B. Tutaj usunięto także to ułatwienie. Tomograf otrzymuje odpowiedzi brzegowe i sam odkrywa:

\[
\text{8 anonimowych portów}
\rightarrow
\text{4 małe domeny}
\rightarrow
\text{2 większe rodziny}
\rightarrow
\text{globalny splot pochodny}.
\]

Testujemy dwie intuicje. Po pierwsze, pod wpływem napięcia najpierw dojrzewają małe koherentne domeny, potem większe domeny obejmują je pamięcią, a dopiero później rodzi się globalna ścieżka. Po drugie, stabilność może pochodzić z relacji, w której każda rodzina przechowuje zmianę drugiej, zamiast z bezruchu każdej z osobna.

## 2. Publiczny kontrakt

Tomograf dostał osiem anonimowych portów, sześć skal, odpowiedź impulsową długości 18, dowolną jednostkową sondę brzegową, możliwość zaciśnięcia jednego portu i budżet 32 zapytań. Zapieczętowany szum względny wynosił 0.0025.

Nie podano par, rodzin A/B, bazy wspólność–różnica, macierzy prywatnych \(B,H,R\), liczby modów pamięci, skal ich narodzin, relacji pochodnej ani grup o tym samym końcowym błysku.

Ewaluator:

```text
564508aaa3881cdca257d205f79e6a0884633885cab0cc165e6b7b998b722019
```

Commitment prawdy:

```text
7e6f256170e4c3fbe88de5b8aa40318c0e321ec24f144a9c971a2d33dc71df09
```

Commitment prognoz:

```text
5e8fae24bf608af676086dfda3362f6dbbb32dc1963c818bbab31358f5b7413a
```

## 3. Dlaczego część wspólna i różnica tworzą pamięć domeny

Dla nieznanej pary \((i,j)\) dopiero po odkryciu inwolucji można zbudować:

\[
c_{ij}=\frac{e_i+e_j}{\sqrt2},\qquad d_{ij}=\frac{e_i-e_j}{\sqrt2}.
\]

W pierwszym dynamicznym lagu amplitudy obu ról są równe:

\[
\alpha^2cc^*+\alpha^2dd^*=\alpha^2(e_ie_i^*+e_je_j^*).
\]

Ślad krzyżowy znika. Pojedyncza fotografia nie ujawnia partnera. W dalszym czasie role mają odmienne pamięci \(r_+\ne r_-\):

\[
(M_k)_{ij}=\frac{\alpha^2}{2}\left(r_+^{k-1}-r_-^{k-1}\right).
\]

Tożsamość domeny jest więc kodowana nie w stanie, lecz w sposobie, w jaki **część wspólna i różnica rozchodzą się w czasie**. Przy głównym szumie pojedynczy lag daje 15.7% poprawnych parowań, zaś pamięć wielolagowa 100%.

## 4. Kaskada domen

| Skala | Mikro — płaski przekrój | Mikro zachowane pamięcią | Makro zachowane pamięcią | Tryb pochodny |
|---:|---:|---:|---:|---:|
| 1 | 100% | 100% | 50% | 0% |
| 2 | 100% | 100% | 50% | 0% |
| 3 | 100% | 100% | 100% | 0% |
| 4 | 0% | 100% | 100% | 0% |
| 5 | 0% | 100% | 100% | 100% |
| 6 | 0% | 100% | 100% | 100% |

Warstwy generatora dojrzewają kolejno: wspólne role mikro (1), różnice mikro (2), wspólne mody makro (3), różnice makro (4), globalny splot różnic (5) i globalny splot wspólności (6).

Najważniejszy jest próg 4. Większe mody przesłaniają lokalne pary tak mocno, że płaskie ponowne grupowanie nie odzyskuje żadnej mikrodomeny. Mimo to ich certyfikat pozostaje zachowany jako dziedziczona pamięć. **Większa domena nie musi ponownie odkrywać swoich części; musi wykazać, że ich nie zastąpiła.**

Użyty test opiera się na skumulowanym symetrycznym przyroście pamięci pomiędzy skalą 2 i 4. Jest to ograniczony certyfikat tej bramki, nie ogólne twierdzenie o wszystkich nieliniowych hierarchiach.

## 5. Nieznane pary i aktywne interwencje

Osiem początkowych sond tworzy ortonormalną bazę Hadamarda, bez informacji o hierarchii. Z wielolagowej odpowiedzi tomograf ocenia wszystkie:

\[
(8-1)!!=105
\]

parowania. Gdy bierna odpowiedź jest symetryczna, wybiera port o największej entropii możliwego partnera. Poprawne zaciski redukują zbiór:

\[
105\rightarrow15\rightarrow3\rightarrow1.
\]

Po znalezieniu czterech par pozostają trzy podziały \(2+2\). Jeden zacisk makro wybiera właściwy. Wszystkie aktywne hierarchie odzyskano 4/4. Koszt: 28 zapytań wobec 24 dla świata biernego.

## 6. Jedna rodzina jako pochodna drugiej

W różnicowym przekroju dwóch odkrytych rodzin tomograf dopasowuje:

\[
\begin{pmatrix}A_{k+1}\\B_{k+1}\end{pmatrix}
\approx T\begin{pmatrix}A_k\\B_k\end{pmatrix}.
\]

Nie wystarcza korelacja. Po dodatniej diagonalnej zmianie gauge’u macierz powinna mieć postać:

\[
T_g\approx\begin{pmatrix}a&-b\\b&a\end{pmatrix}.
\]

Wtedy:

\[
A_{k+1}-aA_k\approx-bB_k,\qquad B_{k+1}-aB_k\approx bA_k.
\]

Dla \(z=A+iB\):

\[
z_{k+1}\approx re^{i\theta}z_k,
\qquad |z_{k+1}|^2\approx r^2|z_k|^2.
\]

Każda strona koduje zmianę drugiej. Stabilna jest relacyjna orbita, promień i faza, nie chwilowy stan jednej rodziny. To daje kilka jednoczesnych zabezpieczeń przed szumem: wielolagową inwolucję mikro, stabilność makropartycji, przeciwny znak sprzężeń, ujemny wyróżnik, równowagę udziału stron i transfer między skalami.

## 7. Kontrole mechanizmu

| Kontrola | Residual rekurencji | Wyróżnik | Udział słabszej strony | Stabilność rodzin | Werdykt |
|---|---:|---:|---:|---:|---|
| COHERENT_DERIVATIVE_BRAID | 0.011619 | -0.400226 | 0.887668 | 1 | COHERENT_DERIVATIVE_BRAID |
| CORRELATED_NOT_DERIVATIVE | 0.014876 | 0.049369 | 0.889113 | 1 | CORRELATED_NOT_DERIVATIVE |
| SINGLE_FAMILY_COLLAPSE | 0.084021 | -0.34767 | 0.001058 | 1 | SINGLE_FAMILY_COLLAPSE |
| IDENTITY_EXCHANGE | 0.337375 | 0.011971 | 0.975011 | 0 | IDENTITY_EXCHANGE |

Kontrole oddzielają: prawdziwy splot pochodny, zwykłą korelację, zapadnięcie jednej rodziny oraz wymianę tożsamości rodzin pomiędzy skalami.

## 8. Wynik ślepy

- klasy: **31/31**;
- mikropary: **27/27** stabilnie identyfikowalnych światów;
- makrorodziny: **27/27**;
- aktywne hierarchie: **4/4**;
- grupy o tym samym końcowym efekcie: **8/8**;
- maksymalny błąd fazy: **5.672e-04 rad**;
- maksymalny błąd promienia: **4.659e-04**.

Rozkład prawdy:

- `COHERENT_DERIVATIVE_BRAID`: 20;
- `CORRELATED_NOT_DERIVATIVE`: 1;
- `IDENTITY_EXCHANGE`: 1;
- `INTERVENTION_SELECTED_DOMAIN_TREE`: 4;
- `NO_STABLE_DOMAIN_TREE`: 4;
- `SINGLE_FAMILY_COLLAPSE`: 1;

## 9. Minimalna pamięć publiczna

Blokowa ranga Hankela daje minimalną realizację brzegową w dokładnym układzie liniowym. Pod szumem granica rangi jest płynna, więc raportujemy punkt operacyjny i przedział.

- punkt: **26/31** światów oraz **88/93** skal;
- przedział: **31/31** światów oraz **93/93** skal.

Nie jest to literalna liczba prywatnych odnóg. Jest to minimalna pamięć publiczna przy zamrożonej rozdzielczości statystycznej.

## 10. Ten sam błysk, różne genealogie

Osiem grup kontrolowało: różne mikropary, różne makrorodziny, różne trajektorie pochodne, różne skale narodzin pamięci, biernie identyczne hierarchie rozdzielane interwencją, prywatne gauge’e będące jednym obiektem publicznym, kontrole mechanizmu oraz brak stabilnego drzewa domen.

Wynik 8/8 oznacza dwie rzeczy naraz: tomograf rozdzielił genealogie, kiedy istniało publiczne doświadczenie rozdzielające, i **nie rozdzielił** czterech prywatnych gauge’ów, gdy wszystkie legalne odpowiedzi były identyczne.

## 11. Odporność

| Szum | Klasy | Mikropary | Makrorodziny | Pojedynczy lag | Wielolagowa pamięć | Fałszywy spójny splot |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00% | 100.0% | 100.0% | 100.0% | 13.0% | 100.0% | 0.0% |
| 0.10% | 100.0% | 100.0% | 100.0% | 15.7% | 100.0% | 0.0% |
| 0.25% | 100.0% | 100.0% | 100.0% | 15.7% | 100.0% | 0.0% |
| 0.50% | 98.7% | 100.0% | 100.0% | 15.7% | 100.0% | 0.0% |
| 1.00% | 94.8% | 100.0% | 100.0% | 15.7% | 100.0% | 0.0% |
| 2.00% | 46.5% | 100.0% | 100.0% | 15.7% | 100.0% | 0.0% |
| 4.00% | 25.2% | 100.0% | 99.3% | 15.7% | 100.0% | 0.0% |
| 8.00% | 25.2% | 100.0% | 97.8% | 15.7% | 100.0% | 0.0% |
| 12.00% | 25.8% | 77.8% | 80.0% | 15.7% | 73.9% | 0.0% |

Mikropary pozostają poprawne do 8% szumu, gdy pełna klasyfikacja globalnego mechanizmu już ostrożnie się załamuje. To pokazuje **hierarchię odporności**: lokalna domena może przeżyć większy szum niż subtelna interpretacja całego splotu. We wszystkich poziomach audytu liczba fałszywych awansów do spójnego splotu wyniosła zero.

## 12. Budżet

- średnio: 24.516;
- mediana: 24;
- maksimum: 28;
- redukcja wobec pełnego surveyu 3 skal × 9 trybów: 88.65%;
- redukcja wobec surveyu 6 skal × 9 trybów: 94.32%.

Nie jest to jeszcze w pełni optymalny eksperymentator online: osiem sond bazowych wykonywane jest zawsze. Adaptacyjne są zaciski i ich kolejność.

## 13. Wnioski dla MRK

**Tożsamość jako zachowana dekompozycja.** Nie jest etykietą portu, lecz trwałością inwolucji i jej ról \(+/-\) podczas rozszerzania pamięci.

**Większa domena nie kasuje mniejszej.** Na większej skali lokalny wzorzec może zniknąć z bieżącego obrazu, ale nadal jest włóknem pamięci większej struktury.

**Stabilność może być ruchem.** Dwie rodziny stale się zmieniają, lecz zachowują wzajemną regułę pochodną, fazę, promień i role.

**Wspólność i różnica są nierozłączne.** Wspólność sama nie niesie orientacji, a różnica bez wspólności nie ma odniesienia. Ich rozbieżna pamięć tworzy podpis domeny.

**Rozwój jest dziedziczeniem certyfikatów.** Naturalna kaskada to:

\[
\text{mikroinwolucja}\rightarrow
\text{wspólność/różnica}\rightarrow
\text{makrorodzina}\rightarrow
\text{para pochodna}\rightarrow
\text{globalna pamięć}.
\]

## 14. No-go

1. Jedna chwila nie identyfikuje domeny.
2. Płaskie ponowne grupowanie na każdej skali nie chroni tożsamości.
3. Korelacja nie oznacza relacji pochodnej.
4. Jedna dominująca rodzina nie jest głęboką relacją dwóch stron.
5. Końcowy błysk nie wyznacza genealogii.
6. Prywatna realizacja nie jest jednoznaczna z brzegu.
7. Dokładny rząd pamięci pod szumem wymaga przedziału, nie pozornej pewności punktowej.

## 15. Granica naukowa

To syntetyczne, liniowe i stacjonarne na każdej skali układy z ośmioma znanymi portami, gotowym typem interwencji oraz podanymi granicami odpowiedzi impulsowej. Nie odkrywano liczby portów, segmentacji surowego sygnału, nieliniowości, spontanicznych narodzin i zaniku domen ani praw fizycznych z danych rzeczywistych.

Bramka nie jest dowodem RH i nie dowodzi ontologii MRK. Dostarcza procedury pilnującej tożsamości dwóch przeciwbieżnych rodzin podczas hierarchicznego wzrostu.

## 16. Werdykt

```text
PASS_UNKNOWN_MICRODOMAIN_INVOLUTIONS_27_OF_27
PASS_UNKNOWN_MACRO_FAMILIES_27_OF_27
PASS_ACTIVE_HIERARCHY_SELECTION_4_OF_4
PASS_DOMAIN_CASCADE_WITH_INHERITED_IDENTITY
PASS_DERIVATIVE_BRAID_VS_CORRELATION_CONTROLS
PASS_OPERATIONAL_MEMORY_INTERVALS_93_OF_93
PASS_ALL_8_ENDPOINT_GENEALOGY_GROUPS
PASS_NO_FALSE_COHERENT_BIRTHS_IN_NOISE_AUDIT

NO_GO_SINGLE_SNAPSHOT_DOMAIN_IDENTITY
NO_GO_FLAT_REDETECTION_AS_SCALE_IDENTITY
NO_GO_CORRELATION_AS_DERIVATIVE_RELATION
NO_GO_SINGLE_FAMILY_AS_DEEP_RELATION
NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_PRIVATE_REALISATION_FROM_BOUNDARY_EQUIVALENCE

OPEN_UNKNOWN_PORT_COUNT
OPEN_NONLINEAR_NONSTATIONARY_DOMAINS
OPEN_CONTINUOUS_RAW_STREAM_SEGMENTATION
OPEN_REAL_PHYSICAL_DATA
RH_PROVED = false
```

## 17. Najczystszy wynik

\[
\boxed{\text{Tożsamość odporna na szum nie musi polegać na zachowaniu stanu.}}
\]

\[
\boxed{\text{Może polegać na zachowaniu wzajemnej reguły zmiany części wspólnej i różnicy.}}
\]

Mała domena rodzi się, gdy dwa anonimowe porty mają wspólną wieloczasową inwolucję. Większa domena rodzi się, gdy obejmuje takie inwolucje bez kasowania ich genealogii. Globalna ścieżka rodzi się, gdy dwie większe rodziny wzajemnie kodują swoje zmiany, pozostają zrównoważone i zachowują role podczas przejścia przez skalę.
