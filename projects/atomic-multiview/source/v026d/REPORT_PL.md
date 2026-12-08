# MRK_PHYSICAL_ATOMIC_MULTIPERSPECTIVE_DECODER_HOLONOMY_AND_BLIND_ELEMENT_IDENTITY_v0.26D

## Raport główny

## Werdykt

```text
PARTIAL_PASS_BLIND_ATOMIC_IDENTITY_AND_SHELL_SIGNAL_WITH_CONFIGURATION_DEPENDENCE
STRUCTURAL_CHECKS=10/11
```

Bramka wykonała następny właściwy krok po v0.26C. Zamiast ponownie pytać, czy abstrakcyjny atlas MHP sam generuje kolejne liczby atomowe, wprowadziliśmy **kilka rzeczywiście mierzalnych perspektyw tego samego atomu** i sprawdziliśmy, czy bez symbolu oraz liczby atomowej można odzyskać ich wspólną tożsamość.

Najważniejszy wynik jest pozytywny:

\[
\boxed{
\text{ten sam pierwiastek został ślepo rozpoznany jako zgodna klasa kilku fizycznych reprezentacji.}
}
\]

Na finalnym holdoucie 20 anonimowych pierwiastków, przy niezależnie przemieszanym porządku rekordów w każdej perspektywie, średnia trafność trzech dopasowań wyniosła:

\[
\boxed{63.33\%}
\]

przy losowej szansie:

\[
\boxed{5\%}.
\]

Wzajemny decoder był lepszy od jednokierunkowego o:

\[
\boxed{11.67\ \text{punktu procentowego}.}
\]

Dla:

\[
\boxed{15\%}
\]

holdoutu wszystkie trzy obce perspektywy zostały jednocześnie przypisane do właściwego atomu.

Jednocześnie bramka nie otrzymała pełnego `PASS`, ponieważ po całkowitym usunięciu perspektywy konfiguracji elektronowej ślad domknięć powłok dał jedynie trend:

\[
p=0.07185,
\]

czyli nie przekroczył zamrożonego progu \(0.05\).

---

# 1. Pytanie bramki

v0.26C pokazała, że abstrakcyjny uczestnik może posiadać niezmiennik zamkniętej drogi przez kilka perspektyw. Nie wykazała jednak, że ten niezmiennik ma specyficzny związek z fizycznym atomem.

Dlatego v0.26D nie próbuje od razu generować atomu z numeru \(n\). Pyta bardziej podstawowo:

> Czy rekordy tego samego fizycznego pierwiastka, oglądane w kilku niezależnych językach pomiarowych, można połączyć w jedną klasę tożsamości wyłącznie przez wzajemne decodery i ich residual zamknięcia?

Jeżeli odpowiedź brzmi „tak”, atom może być operacyjnie traktowany nie jako pojedynczy wektor, lecz jako:

\[
\boxed{
\text{rodzina lokalnych reprezentacji wraz z legalnymi przejściami pomiędzy nimi}.}
\]

To jest dokładnie kierunek obecnego MRK:

\[
\text{obiekt}
\neq
\text{jeden obraz},
\]

lecz:

\[
\text{obiekt}
=
\text{koherencja transformacji perspektyw}.
\]

---

# 2. Cztery fizyczne perspektywy

Do runtime weszły 93 rekordy posiadające wymagany rdzeń danych. Każdy rekord otrzymał anonimową nazwę. Kernel nie znał symbolu pierwiastka ani liczby atomowej.

## 2.1. Konfiguracja graniczna

Z zapisu konfiguracji elektronowej wyprowadzono 14 kanałów opisujących między innymi:

- najwyższą jawną powłokę;
- obsadzenia aktywnych kanałów \(s,p,d,f\);
- liczbę otwartych podpowłok;
- przybliżoną liczbę niesparowanych kierunków;
- ostatni typ aktywnej podpowłoki.

Rdzeń gazu szlachetnego nie był rozwijany. Kernel nie otrzymał sumy wszystkich elektronów, która trywialnie odtwarzałaby \(Z\) dla neutralnego atomu.

## 2.2. Odpowiedź energetyczna

Osiem kanałów obejmowało:

- elektroujemność;
- pierwszą energię jonizacji;
- powinowactwo elektronowe;
- znaczniki brakujących pomiarów;
- bezwymiarowe relacje pomiędzy tymi wielkościami.

## 2.3. Geometria i faza

Osiem kanałów obejmowało:

- promień atomowy;
- gęstość;
- lokalne kombinacje skali i upakowania;
- stan gazowy, ciekły albo stały.

Masa atomowa nie była używana przez runtime.

## 2.4. Termika i elastyczność chemiczna

Szesnaście kanałów obejmowało:

- temperaturę topnienia;
- temperaturę wrzenia;
- szerokość przedziału przemiany;
- stan skupienia;
- minimalny, maksymalny i średni stan utlenienia;
- liczbę oraz rozpiętość dopuszczalnych stanów;
- obecność stanów dodatnich, ujemnych i zerowego.

Te cztery perspektywy są różnymi przekrojami tego samego obiektu. Żadna sama nie jest pełnym atomem.

---

# 3. Ślepy protokół

## 3.1. Firewall etykiet

Runtime nie otrzymał:

```text
AtomicNumber
Symbol
Name
GroupBlock
YearDiscovered
AtomicMass
CPKHexColor
```

Pola te zostały otwarte dopiero po zapisaniu anonimowych wyników.

## 3.2. Podział

Zamrożony podział:

| część | liczba rekordów |
|---|---:|
| development | 55 |
| validation | 18 |
| final holdout | 20 |

Hiperparametry wybrano wyłącznie na development/validation. Następnie zapisano i zahaszowano `model_freeze.json`. Dopiero potem model został ponownie dopasowany na 73 anchorach i uruchomiony na finalnym holdoucie.

Każda perspektywa holdoutu została niezależnie przemieszana. Kolejność wierszy nie mogła zatem działać jako ukryty identyfikator.

## 3.3. Wybrany decoder

Walidacja wybrała:

```text
alpha = 1e-5
gamma = 0.001
```

dla wzajemnej regresji jądrowej RBF.

Nie przyjęto, że decoder przeciwny jest mechaniczną odwrotnością pierwszego. Każdy kierunek był uczony niezależnie:

\[
D_{i\to j},
\qquad
D_{j\to i}.
\]

---

# 4. Atom jako zgodność dwóch kierunków

Dla kandydackiej pary rekordów \(a\) i \(b\) koszt dopasowania był sumą dwóch niedomknięć:

\[
C_{ij}(a,b)=
\widetilde d_j
\left(
D_{i\to j}(X_a^{(i)}),
X_b^{(j)}
\right)
+
\widetilde d_i
\left(
D_{j\to i}(X_b^{(j)}),
X_a^{(i)}
\right).
\]

Nie wystarczało więc, że perspektywa \(i\) potrafi przewidzieć obraz w \(j\). Obraz \(j\) musiał również wrócić do \(i\).

Cały holdout dopasowywano metodą węgierską, zachowując warunek jeden-do-jednego.

## Wyniki finalnego holdoutu

| przejście z konfiguracji do… | decoder jednokierunkowy | decoder wzajemny |
|---|---:|---:|
| odpowiedzi energetycznej | 65% | **65%** |
| geometrii i fazy | 45% | **70%** |
| termiki i utlenienia | 45% | **55%** |
| **średnia** | 51.67% | **63.33%** |

Dla 20 kandydatów losowa trafność wynosi 5%.

Wzajemność dała największy zysk w przejściu:

\[
\text{konfiguracja}
\leftrightarrow
\text{geometria}:
\quad
45\%\to70\%.
\]

To jest dokładnie własność, której szukaliśmy w MRK: **tożsamość nie jest wymuszana jednym kierunkiem odczytu; rodzi się z obustronnego domknięcia.**

---

# 5. Jedno centrum z czterech lokalnych obrazów

Dla każdego elementu z perspektywy konfiguracji sprawdzono trzy niezależne przypisania.

Wynik:

\[
\boxed{15\%}
\]

rekordów miało jednocześnie poprawny odpowiednik w perspektywie:

- energetycznej;
- geometrycznej;
- termiczno-chemicznej.

Po odślepieniu były to:

```text
Xe (Z=54)
Cs (Z=55)
Np (Z=93)
```

Nie nadajemy tym trzem przykładom osobnego znaczenia fizycznego. Pokazują jedynie, że istnieją elementy, dla których cztery bardzo różne języki pomiarowe zostały połączone w jedną klasę bez etykiety.

---

# 6. Kontrole, które wykluczają prosty artefakt

## 6.1. Poprawna para ma niższy koszt zamknięcia

Mediana odpornie znormalizowanego kosztu:

\[
\text{poprawne pary}=-1.43471,
\]

\[
\text{błędne pary}=0.13425.
\]

Wartość ujemna nie oznacza „ujemnej energii”. Koszty zostały wycentrowane medianą i skalowane IQR. Istotna jest ich pozycja względna.

Test permutacyjny:

\[
\boxed{p=0.001996.}
\]

## 6.2. Zerwanie wspólnych anchorów

W 200 kontrolach korespondencję anchorów losowo przemieszano przed nauką decoderów.

Średnia trafność null:

\[
\boxed{5.59\%}
\]

wobec:

\[
\boxed{63.33\%}
\]

w prawdziwej relacji.

Test:

\[
\boxed{p=0.004975.}
\]

To pokazuje, że model nie korzysta jedynie z ogólnych rozkładów właściwości. Potrzebuje poprawnego doświadczenia, które pomiary należą do tego samego obiektu na anchorach.

## 6.3. Nazwy i kolejność nie mają znaczenia

Po wspólnym przemianowaniu wszystkich uczestników podpisy wróciły dokładnie:

\[
\max\Delta=0.
\]

## 6.4. Gauge perspektywy

Każdy chart otrzymał niezależną ortogonalną zmianę współrzędnych. Decodery zostały przetransportowane kowariantnie.

Maksymalna zmiana podpisu:

\[
\boxed{2.96\cdot10^{-9}.}
\]

Niezależne ponowne uczenie w obróconych chartach dało nieco większy błąd numeryczny:

\[
1.51\cdot10^{-8},
\]

co jest diagnostyką uwarunkowania solvera, a nie zmianą relacyjnego wyniku.

---

# 7. Podpis zamkniętych dróg

Dla każdej pary perspektyw zbudowano residual roundtripu:

\[
\eta_{ij}(a).
\]

Dodatkowo wykonano trzy pełne cykle w różnych kolejnościach:

\[
0\to1\to2\to3\to0,
\]

\[
0\to2\to1\to3\to0,
\]

\[
0\to3\to2\to1\to0.
\]

Podpis elementu:

\[
\mathcal H(a)
\in
\mathbb R^9.
\]

Kolejność perspektyw pozostała w pamięci. Mediana różnicy dwóch cykli wyniosła:

\[
\boxed{0.45762,}
\]

a wszystkie 93 elementy miały różnicę większą niż \(10^{-8}\).

Oznacza to:

\[
\boxed{
\text{zamknięcie nie usuwa historii kolejności transformacji.}
}
\]

---

# 8. Czy podpis widzi powłoki atomowe?

Po pełnym zamrożeniu modelu otwarto liczbę atomową wyłącznie audytorowi. Elementy uporządkowano według \(Z\), a na każdej granicy zmierzono zmianę podpisu:

\[
J_Z=\|\mathcal H(Z^+)-\mathcal H(Z)\|.
\]

Dla domknięć:

\[
2,10,18,36,54,86
\]

uzyskano:

| \(Z\) | skok | percentyl wśród wszystkich granic |
|---:|---:|---:|
| 2 | 6.2256 | 89.13% |
| 10 | 12.7691 | 97.83% |
| 18 | 4.5651 | 77.17% |
| 36 | 6.5048 | 91.30% |
| 54 | 12.1820 | 96.74% |
| 86 | 4.6605 | 79.35% |

Średni skok domknięć:

\[
\boxed{7.81786}
\]

wobec średniej null:

\[
\boxed{3.51219.}
\]

Test permutacyjny:

\[
\boxed{p=0.000750.}
\]

W sensie operacyjnym podpis zamkniętych dróg zachował więc część fizycznej organizacji powłokowej.

---

# 9. Najważniejsza kontrola: bez konfiguracji elektronowej

Perspektywa konfiguracji niesie bezpośrednią informację o strukturze powłok. Dlatego usunięto ją całkowicie i ponowiono analizę wyłącznie na:

- odpowiedzi energetycznej;
- geometrii i fazie;
- termice oraz stanach utlenienia.

Średni skok na domknięciach pozostał większy od null:

\[
3.52935
\quad\text{wobec}\quad
2.27743.
\]

Jednak test dał:

\[
\boxed{p=0.07185.}
\]

To jest wartościowy trend, ale nie zaliczenie zamrożonego progu.

Dlatego końcowy werdykt brzmi **PARTIAL PASS**, a nie pełny `PASS`.

Najuczciwsza interpretacja:

\[
\boxed{
\text{zamknięta zgodność wielu perspektyw rozpoznaje atom, lecz pełna specyficzność powłokowa nadal częściowo zależy od jawnej perspektywy konfiguracji.}
}
\]

---

# 10. Czy holonomia jest lepsza niż surowe właściwości?

Nie wykazaliśmy tego.

Połączony surowy wektor fizyczny również dawał bardzo silny sygnał domknięć:

\[
\boxed{p=4.99975\cdot10^{-5}.}
\]

W tej bramce surowe cechy zaznaczały powłoki silniej i bardziej równomiernie niż podpis zamkniętych dróg.

To nie unieważnia holonomii. Jej wartością jest coś innego:

- łączy różne reprezentacje przez wzajemne decodery;
- zapewnia test roundtripu;
- zachowuje kolejność przejścia;
- daje reprezentacyjnie kowariantny podpis;
- pozwala pytać o ten sam obiekt bez jednego globalnego języka.

Nie ma natomiast podstaw do twierdzenia, że obecny dziewięciokanałowy podpis jest lepszym kompresorem fizyki atomowej niż pełne dane wejściowe.

---

# 11. Co to zmienia względem v0.26C

v0.26C znalazła abstrakcyjny graf i niezmienniki zamkniętych dróg, ale nie przeszła audytu fizycznej liczby atomowej.

v0.26D robi istotny krok dalej:

\[
\boxed{
\text{fizyczne perspektywy tego samego pierwiastka rzeczywiście potrafią wzajemnie rozpoznać swoją wspólną tożsamość.}
}
\]

Tożsamość atomu nie jest tutaj jednym numerem ani jednym profilem. Jest zgodnością:

\[
\boxed{
\mathcal A
\sim
\left\{
X^{configuration},
X^{energy},
X^{geometry},
X^{thermal/chemical};
D_{ij}
\right\}.
}
\]

Jeżeli usuniemy poprawne relacje pomiędzy anchorami, wynik znika. To wskazuje, że nośnikiem jest naprawdę **atlas transformacji**, a nie tylko statystyczna bliskość rozkładów.

---

# 12. Znaczenie dla planu dalszego MRK

Nie trzeba wracać do mechanicznego budowania całego świata od pojedynczego \(n\) przy każdym zapytaniu.

v0.26D wspiera architekturę:

```text
fizyczne perspektywy kalibracyjne
→ wzajemne decodery
→ zamrożony atlas atomowy
→ ślepy odczyt nowego atomu przez kilka portów
→ residual otwierający tylko niedomkniętą perspektywę
```

Następny poziom nie powinien już pytać tylko:

> „czy to ten sam atom?”

Powinien sprawdzić:

> „czy wzajemnie rozpoznany atom może zachować swoją klasę tożsamości podczas rzeczywistej perturbacji: jonizacji, zmiany stanu utlenienia, wzbudzenia albo wejścia w wiązanie?”

To rozdzieli:

\[
\text{zmianę perspektywy tego samego atomu}
\]

od:

\[
\text{narodzin nowego stanu relacyjnego atomu}.
\]

Naturalna kolejna bramka:

```text
MRK_ATOMIC_STATE_PERTURBATION_TRANSPORT
AND_IDENTITY_PRESERVING_IONIZATION_BONDING_REOPEN_v0.26E
```

Jej rdzeń powinien użyć rzeczywistych rodzin stanów jednego pierwiastka — neutralnego, jonowego, wzbudzonego i związanego — oraz sprawdzić, co pozostaje niezmiennikiem, a jaki residual musi przejść do nowej pamięci relacyjnej.

---

# Końcowa synteza

\[
\boxed{
\textbf{Atom nie został wyprowadzony z numeru; został ślepo rozpoznany jako ten sam obiekt przechodzący przez kilka fizycznych perspektyw.}
}
\]

\[
\boxed{
\textbf{Wzajemność była istotna: przejście w obie strony poprawiło dopasowanie i odróżniło prawdziwe korespondencje od przypadkowych.}
}
\]

\[
\boxed{
\textbf{Residual zamkniętych dróg zachował istotny ślad powłok, ale kontrola bez konfiguracji elektronowej nie osiągnęła jeszcze pełnej istotności.}
}
\]

Dlatego właściwy status to:

```text
mocny postęp architektoniczny i fizyczny
+
udane ślepe rozpoznanie tożsamości atomu
+
istotny podpis powłokowy
-
brak niezależnej certyfikacji powłok bez perspektywy konfiguracji
```

Nie mamy jeszcze kompletnego atomowego kompilatora. Mamy jednak pierwszy fizycznie zakotwiczony dowód, że **to samo może zostać rozpoznane jako to samo przez zamkniętą współpracę różnych reprezentacji**.
