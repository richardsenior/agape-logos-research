# MRK v0.24B — wynik główny

## Werdykt

```text
PASS_ADAPTER_COMPILER_AND_BLIND_BISIMULATION_EVALUATOR_WITH_EXACT_OPAQUE_FORMAL_RECOVERY_AND_SINGLE_EDGE_REJECTION__EEG_HOLDOUT_PROTEIN_AND_WATER_COMMON_OPERATOR_NOT_CERTIFIED
```

W zapisie skróconym:

\[
\boxed{
\texttt{COMPILER PASS}
\land
\texttt{BLIND FORMAL BISIMULATION PASS}
\land
\texttt{S4 SCHEMA PASS}
\land
\texttt{COMMON MECHANISM NOT CERTIFIED}
}
\]

## Odpowiedź bramki

v0.24B rozstrzyga, że zamrożony język MRK‑RIL 1.0 może zostać rozszerzony o **deterministyczny kompilator adapterów** oraz ewaluator dokładnej i empirycznej bisymulacji. Nowy filar może zadeklarować własne współrzędne, typy sekwencji i podział danych, a kompilator wytwarza adapter bez zmiany alfabetu jądra:

\[
\boxed{\operatorname{ROUTE},\operatorname{WRITE},\operatorname{RECHART}}
\]

`EXTEND` pozostaje zablokowane.

Jednocześnie zamrożony operator przejść wyprowadzony z EEG **nie przeniósł się bez refitu** na chronologiczny holdout EEG, trajektorie szkieletu białek ani trajektorię rotora wody. Wspólny format i wspólny interpreter zostały potwierdzone; wspólny operator fizyczny — nie.

## 1. Co zostało zbudowane

Kompilator przyjmuje deklaratywną specyfikację adaptera i wykonuje:

1. walidację ścisłego schematu JSON;
2. blokadę nowych prymitywów i `EXTEND`;
3. audyt przecieku etykiet celu;
4. kalibrację tylko na zadeklarowanym segmencie kalibracyjnym;
5. utworzenie czterech portów relacyjnych `Q00…Q11`;
6. wygenerowanie deterministycznego adaptera i SHA‑256 receipt;
7. uruchomienie tego samego interpretera MRK‑RIL;
8. test transferu operatora bez strojenia na celu.

Skompilowano sześć adapterów, w tym trzy formalne i trzy strumieniowe. Osiem ujemnych prób kompilatora zostało prawidłowo odrzuconych.

## 2. Formalnie zaślepiona bisymulacja

Referencyjny automat `D4` został przepisany przez ukryte permutacje nazw stanów i działań. Ewaluator otrzymał tablice przejść i obserwacje, ale nie mapę ukrytego izomorfizmu.

| Próba | Wynik |
|---|---:|
| Dokładnie przemapowany nośnik | **ACCEPT** |
| Relacja bisymulacji | **8 stanów** |
| Próby permutacji działań | **1** |
| Pojedynczo zmieniona krawędź | **REJECT** |
| Próby dla near miss | **2** |
| Minimalne klasy źródła / near miss | **8 / 8** |
| Mapa stanów po unblind | **zgodna** |
| Mapa działań po unblind | **zgodna** |

Wniosek:

> Ta sama liczba stanów minimalnych nie wystarcza. Bisymulacja zachowuje całe prawo przejść i obserwacji; jedna krawędź może ją zniszczyć.

## 3. Audyt wspólnego runtime

| Wielkość | Wynik |
|---|---:|
| Round‑trip | **19722** |
| Typowane `ROUTE` | **19631** |
| `RECHART` | **78816** |
| `WRITE` | **3072** |
| Zablokowane błędne źródła formalne | **48** |
| Zablokowane odwrócenia kolejności | **19583** |
| Zablokowane przejścia między sekwencjami | **6** |
| Naruszenia semantyczne | **0** |

Ten sam interpreter wykonał formalny automat, 14 980 ramek EEG, 1808 pozycji szkieletu białek i 2910 stanów rotora wody.

## 4. Zamrożony operator źródłowy

Na kalibracji EEG zbudowano czterostanowy operator:

\[
K_{ij}
=
\frac{N_{ij}+\tfrac12}{\sum_k N_{ik}+2},
\]

gdzie stany odpowiadają znakom relacji:

\[
\operatorname{sgn}(O1-O2)
\times
\operatorname{sgn}(T7-T8).
\]

Operator ma SHA‑256:

```text
39eb1a380a970d1cdf91800e086a893ca202f6eb586626bbf76ec0329b4977e5
```

Ten sam hash został użyty w każdej próbie celu. Nie wykonano refitu.

Warunek PASS wymagał jednocześnie:

\[
\overline{JS}_{target}
\le
\overline{JS}_{EEG-dev}+0.01,
\]

\[
CI_{0.95}^{lower}
\bigl(L_{persistence}-L_{source}\bigr)>0,
\]

oraz:

\[
L_{source}
\le
L_{target-cal}+0.05\ \text{bit/przejście}.
\]

## 5. Wyniki transferu

| Próba | JSD | Próg | Zysk nad bezwładnością | 95% CI | Klasyfikacja |
|---|---:|---:|---:|---:|---|
| EEG development | 0.055246 | 0.065246 | +0.096979 | [+0.062563, +0.130571] | `CERTIFIED` |
| EEG holdout | 0.078459 | 0.065246 | -0.014785 | [-0.041452, +0.013273] | `BLIND_OPERATOR_TRANSFER_NOT_CERTIFIED` |
| Białka | 0.233120 | 0.065246 | -0.344551 | [-0.405091, -0.290740] | `STABLE_TARGET_OPERATOR_MISMATCH` |
| Woda | 0.066281 | 0.065246 | -0.049118 | [-0.084260, -0.012046] | `BLIND_OPERATOR_TRANSFER_NOT_CERTIFIED` |

### EEG development

Kontrola dodatnia przeszła wszystkie trzy kryteria. Zamrożony operator był lepszy od nullu bezwładności o:

\[
0.096979
\ \text{bit/przejście}.
\]

### Chronologiczny holdout EEG

Holdout nie przeszedł JSD ani kryterium specyficzności. Null oparty wyłącznie na prawdopodobieństwie pozostania w tym samym stanie był nieznacznie lepszy:

\[
L_{source}=0.989048,
\qquad
L_{persistence}=0.974264.
\]

To pokazuje dryf operatora również wewnątrz filaru EEG.

### Białka

Białkowy operator jest stabilny wewnętrznie:

\[
JS_{protein,cal\to hold}=0.012846,
\]

ale daleki od operatora EEG:

\[
JS_{EEG\to protein}=0.233120.
\]

Własny operator kalibracyjny białek poprawia log-loss względem EEG o:

\[
0.799549
\ \text{bit/przejście}.
\]

To jest mocny wynik ujemny: brak transferu nie wynika wyłącznie z niestabilności celu.

### Woda

Odległość JSD wody była bliska progowi, lecz kryterium specyficzności odrzuciło transfer. Null bezwładności był lepszy od zamrożonego EEG o:

\[
0.049118
\ \text{bit/przejście}.
\]

To ujawnia ważną pułapkę: podobne macierze przejść mogą powstać dlatego, że oba układy długo pozostają w tym samym porcie. Wspólna bezwładność nie jest jeszcze wspólnym prawem relacyjnym.

## 6. Drabina konformancji

| Poziom | Wynik |
|---|---|
| `S0` — kodowalność | **PASS** |
| `S1` — round‑trip | **PASS** |
| `S2` — typy i kolejność | **PASS** |
| `S3_STRUCTURAL` — runtime/interwencje | **PASS** |
| `S4_SCHEMA` — wspólny kompilator i szkielet | **PASS** |
| `S4_MECHANISM` — jeden operator bez refitu | **NOT CERTIFIED** |

## 7. Najgłębszy wniosek

> Wspólny język filarów jest realny na poziomie typów, kolejności, obserwatora i kompilacji. Wspólny operator nie może jednak być utożsamiany z surową macierzą przejść, ponieważ ta silnie miesza prawo relacyjne z czasem przebywania, bezwładnością oraz chartem domenowym.

v0.24B wyznacza więc nową granicę:

\[
\boxed{
\text{wspólna gramatyka}
\neq
\text{wspólna statystyka przejść}
\neq
\text{wspólny mechanizm}
}
\]

## 8. Walidacja

| Audyt | Wynik |
|---|---:|
| Kryteria bramki | **49/49 PASS** |
| Kontrole | **19/19 PASS** |
| Obowiązki adapterów | **36/36 PASS** |
| Testy automatyczne | **1899 passed** |
| Deterministyczne pliki | **17/17 identycznych** |
| Protocol seal | `4fdf9617c6c4fdf8053abbcb461c8cecf1ff93e908b049d6fceb9a6605fc381c` |

## 9. Granica twierdzeń

Formalna próba jest obliczeniowo zaślepiona względem ukrytej mapy. Próby empiryczne są natomiast **post‑exploratory, protocol‑sealed replay**, a nie niezależnym eksperymentem investigator‑blind. Dane wody są wynikiem wcześniejszego modelu projektowego, nie niezależnym pomiarem fizycznym.

Pomocniczy protokół zewnętrzny `4HHB + 1AKE` nie został wykonany: zapis `1AKE` został zablokowany na warstwie transportowej, a protokół nie dopuszczał częściowej analizy tylko jednego wpisu. Próba jest jawnie wyłączona z bramki i werdyktu mechanistycznego.

## 10. Następna bramka

Naturalnym krokiem jest:

```text
MRK_RELATIONAL_NULL_RESISTANT_OPERATOR_DISCOVERY_AND_PREREGISTERED_EXTERNAL_HOLDOUT_v0_24C
```

Jej celem powinno być odkrycie operatora po wyilorazowaniu bezwładności, skali czasu i arbitralnego chartu, a następnie zapieczętowany test na danych, których współrzędne nie były dostępne podczas zamrażania prawa.
