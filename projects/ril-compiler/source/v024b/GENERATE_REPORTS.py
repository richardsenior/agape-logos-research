from __future__ import annotations

from pathlib import Path
import json

from src.io_utils import sha256_file, write_text

ROOT = Path(__file__).resolve().parent
summary = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
emp = json.loads((ROOT / "results/empirical_transfer.json").read_text(encoding="utf-8"))
formal = json.loads((ROOT / "results/formal_blind_audit.json").read_text(encoding="utf-8"))
runtime = json.loads((ROOT / "results/runtime_conformance.json").read_text(encoding="utf-8"))
compiler = json.loads((ROOT / "results/compiler_receipts.json").read_text(encoding="utf-8"))
controls = json.loads((ROOT / "results/control_summary.json").read_text(encoding="utf-8"))
obligations = json.loads((ROOT / "results/obligation_summary.json").read_text(encoding="utf-8"))
gate = json.loads((ROOT / "results/gate_summary.json").read_text(encoding="utf-8"))
protocol = json.loads((ROOT / "config/frozen_protocol.json").read_text(encoding="utf-8"))
upstream = json.loads((ROOT / "config/upstream_v0_24A.json").read_text(encoding="utf-8"))
test_summary = json.loads((ROOT / "results/test_summary.json").read_text(encoding="utf-8")) if (ROOT / "results/test_summary.json").exists() else {"passed": 0, "pass": False}
test_passed = int(test_summary.get("passed_count", test_summary.get("passed", 0)))
determinism = json.loads((ROOT / "results/determinism_certificate.json").read_text(encoding="utf-8")) if (ROOT / "results/determinism_certificate.json").exists() else {"identical": 0, "total": 0, "pass": False}

r = emp["results"]
dev = r["eeg_development_positive_control"]
eeg = r["eeg_chronological_holdout"]
protein = r["protein_group_holdout"]
water = r["water_R_OO_extrapolation_holdout"]


def f(value: float, digits: int = 6) -> str:
    return f"{value:.{digits}f}"


verdict = summary["verdict"]

main = rf"""# MRK v0.24B — wynik główny

## Werdykt

```text
{verdict}
```

W zapisie skróconym:

\[
\boxed{{
\texttt{{COMPILER PASS}}
\land
\texttt{{BLIND FORMAL BISIMULATION PASS}}
\land
\texttt{{S4 SCHEMA PASS}}
\land
\texttt{{COMMON MECHANISM NOT CERTIFIED}}
}}
\]

## Odpowiedź bramki

v0.24B rozstrzyga, że zamrożony język MRK‑RIL 1.0 może zostać rozszerzony o **deterministyczny kompilator adapterów** oraz ewaluator dokładnej i empirycznej bisymulacji. Nowy filar może zadeklarować własne współrzędne, typy sekwencji i podział danych, a kompilator wytwarza adapter bez zmiany alfabetu jądra:

\[
\boxed{{\operatorname{{ROUTE}},\operatorname{{WRITE}},\operatorname{{RECHART}}}}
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
| Relacja bisymulacji | **{formal['pre_unblind']['exact']['relation_size']} stanów** |
| Próby permutacji działań | **{formal['pre_unblind']['exact']['attempts']}** |
| Pojedynczo zmieniona krawędź | **REJECT** |
| Próby dla near miss | **{formal['pre_unblind']['near_miss']['attempts']}** |
| Minimalne klasy źródła / near miss | **8 / 8** |
| Mapa stanów po unblind | **zgodna** |
| Mapa działań po unblind | **zgodna** |

Wniosek:

> Ta sama liczba stanów minimalnych nie wystarcza. Bisymulacja zachowuje całe prawo przejść i obserwacji; jedna krawędź może ją zniszczyć.

## 3. Audyt wspólnego runtime

| Wielkość | Wynik |
|---|---:|
| Round‑trip | **{runtime['totals']['roundtrip_cases']}** |
| Typowane `ROUTE` | **{runtime['totals']['route_cases']}** |
| `RECHART` | **{runtime['totals']['rechart_cases']}** |
| `WRITE` | **{runtime['totals']['write_cases']}** |
| Zablokowane błędne źródła formalne | **{runtime['totals']['type_blocked_cases']}** |
| Zablokowane odwrócenia kolejności | **{runtime['totals']['reverse_order_blocked_cases']}** |
| Zablokowane przejścia między sekwencjami | **{runtime['totals']['cross_sequence_blocked_cases']}** |
| Naruszenia semantyczne | **{runtime['total_violations']}** |

Ten sam interpreter wykonał formalny automat, 14 980 ramek EEG, 1808 pozycji szkieletu białek i 2910 stanów rotora wody.

## 4. Zamrożony operator źródłowy

Na kalibracji EEG zbudowano czterostanowy operator:

\[
K_{{ij}}
=
\frac{{N_{{ij}}+\tfrac12}}{{\sum_k N_{{ik}}+2}},
\]

gdzie stany odpowiadają znakom relacji:

\[
\operatorname{{sgn}}(O1-O2)
\times
\operatorname{{sgn}}(T7-T8).
\]

Operator ma SHA‑256:

```text
{summary['source_operator_sha256']}
```

Ten sam hash został użyty w każdej próbie celu. Nie wykonano refitu.

Warunek PASS wymagał jednocześnie:

\[
\overline{{JS}}_{{target}}
\le
\overline{{JS}}_{{EEG-dev}}+0.01,
\]

\[
CI_{{0.95}}^{{lower}}
\bigl(L_{{persistence}}-L_{{source}}\bigr)>0,
\]

oraz:

\[
L_{{source}}
\le
L_{{target-cal}}+0.05\ \text{{bit/przejście}}.
\]

## 5. Wyniki transferu

| Próba | JSD | Próg | Zysk nad bezwładnością | 95% CI | Klasyfikacja |
|---|---:|---:|---:|---:|---|
| EEG development | {f(dev['target']['source_to_holdout_distance']['mean_row_js'])} | {f(dev['thresholds']['frozen_js_threshold'])} | {dev['losses']['source_gain_over_persistence_bits']:+.6f} | [{dev['losses']['gain_bootstrap_ci']['lower']:+.6f}, {dev['losses']['gain_bootstrap_ci']['upper']:+.6f}] | `CERTIFIED` |
| EEG holdout | {f(eeg['target']['source_to_holdout_distance']['mean_row_js'])} | {f(eeg['thresholds']['frozen_js_threshold'])} | {eeg['losses']['source_gain_over_persistence_bits']:+.6f} | [{eeg['losses']['gain_bootstrap_ci']['lower']:+.6f}, {eeg['losses']['gain_bootstrap_ci']['upper']:+.6f}] | `{eeg['classification']}` |
| Białka | {f(protein['target']['source_to_holdout_distance']['mean_row_js'])} | {f(protein['thresholds']['frozen_js_threshold'])} | {protein['losses']['source_gain_over_persistence_bits']:+.6f} | [{protein['losses']['gain_bootstrap_ci']['lower']:+.6f}, {protein['losses']['gain_bootstrap_ci']['upper']:+.6f}] | `{protein['classification']}` |
| Woda | {f(water['target']['source_to_holdout_distance']['mean_row_js'])} | {f(water['thresholds']['frozen_js_threshold'])} | {water['losses']['source_gain_over_persistence_bits']:+.6f} | [{water['losses']['gain_bootstrap_ci']['lower']:+.6f}, {water['losses']['gain_bootstrap_ci']['upper']:+.6f}] | `{water['classification']}` |

### EEG development

Kontrola dodatnia przeszła wszystkie trzy kryteria. Zamrożony operator był lepszy od nullu bezwładności o:

\[
{dev['losses']['source_gain_over_persistence_bits']:.6f}
\ \text{{bit/przejście}}.
\]

### Chronologiczny holdout EEG

Holdout nie przeszedł JSD ani kryterium specyficzności. Null oparty wyłącznie na prawdopodobieństwie pozostania w tym samym stanie był nieznacznie lepszy:

\[
L_{{source}}={eeg['losses']['frozen_source']['mean_bits']:.6f},
\qquad
L_{{persistence}}={eeg['losses']['frozen_persistence_null']['mean_bits']:.6f}.
\]

To pokazuje dryf operatora również wewnątrz filaru EEG.

### Białka

Białkowy operator jest stabilny wewnętrznie:

\[
JS_{{protein,cal\to hold}}={protein['target']['internal_calibration_to_holdout_distance']['mean_row_js']:.6f},
\]

ale daleki od operatora EEG:

\[
JS_{{EEG\to protein}}={protein['target']['source_to_holdout_distance']['mean_row_js']:.6f}.
\]

Własny operator kalibracyjny białek poprawia log-loss względem EEG o:

\[
{protein['losses']['source_minus_target_oracle_bits']:.6f}
\ \text{{bit/przejście}}.
\]

To jest mocny wynik ujemny: brak transferu nie wynika wyłącznie z niestabilności celu.

### Woda

Odległość JSD wody była bliska progowi, lecz kryterium specyficzności odrzuciło transfer. Null bezwładności był lepszy od zamrożonego EEG o:

\[
{-water['losses']['source_gain_over_persistence_bits']:.6f}
\ \text{{bit/przejście}}.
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
\boxed{{
\text{{wspólna gramatyka}}
\neq
\text{{wspólna statystyka przejść}}
\neq
\text{{wspólny mechanizm}}
}}
\]

## 8. Walidacja

| Audyt | Wynik |
|---|---:|
| Kryteria bramki | **{gate['passed']}/{gate['total']} PASS** |
| Kontrole | **{controls['passed']}/{controls['total']} PASS** |
| Obowiązki adapterów | **{obligations['passed']}/{obligations['total']} PASS** |
| Testy automatyczne | **{test_passed} passed** |
| Deterministyczne pliki | **{determinism['identical']}/{determinism['total']} identycznych** |
| Protocol seal | `{summary['protocol_seal']}` |

## 9. Granica twierdzeń

Formalna próba jest obliczeniowo zaślepiona względem ukrytej mapy. Próby empiryczne są natomiast **post‑exploratory, protocol‑sealed replay**, a nie niezależnym eksperymentem investigator‑blind. Dane wody są wynikiem wcześniejszego modelu projektowego, nie niezależnym pomiarem fizycznym.

Pomocniczy protokół zewnętrzny `4HHB + 1AKE` nie został wykonany: zapis `1AKE` został zablokowany na warstwie transportowej, a protokół nie dopuszczał częściowej analizy tylko jednego wpisu. Próba jest jawnie wyłączona z bramki i werdyktu mechanistycznego.

## 10. Następna bramka

Naturalnym krokiem jest:

```text
MRK_RELATIONAL_NULL_RESISTANT_OPERATOR_DISCOVERY_AND_PREREGISTERED_EXTERNAL_HOLDOUT_v0_24C
```

Jej celem powinno być odkrycie operatora po wyilorazowaniu bezwładności, skali czasu i arbitralnego chartu, a następnie zapieczętowany test na danych, których współrzędne nie były dostępne podczas zamrażania prawa.
"""
write_text(ROOT / "MRK_v0_24B_WYNIK_GLOWNY_PL.md", main)

report = rf"""# RAPORT MRK v0.24B

## 1. Cel

Celem bramki było przejście od ręcznie pisanych adapterów v0.24A do kompilatora zdolnego przyjąć nowy filar bez zmiany jądra MRK‑RIL 1.0. Drugi cel był trudniejszy: odróżnić wspólną reprezentację od rzeczywistego transferu operatora.

Bramka została zaprojektowana tak, aby mogła zakończyć się metodologicznym PASS i jednocześnie mechanistycznym wynikiem ujemnym. Jest to konieczne, ponieważ wymuszanie dodatniego transferu prowadziłoby do dopasowania filarów do oczekiwanej teorii.

## 2. Dziedziczenie i freeze

Specyfikacja MRK‑RIL 1.0 jest bajtowo identyczna z v0.24A. SHA‑256 pakietu upstream:

```text
{upstream['package_sha256']}
```

Protocol seal v0.24B:

```text
{summary['protocol_seal']}
```

Seal obejmuje protokół, specyfikację języka, schemat kompilatora, adaptery, formalne holdouty i kod ewaluatora. Klucz ukrytego izomorfizmu jest z niego wyłączony.

## 3. Kontrakt kompilatora

Specyfikacja źródłowa zawiera:

- identyfikator i filar;
- poziom dowodu oraz granicę roszczeń;
- typ `finite_machine` albo `relational_stream`;
- źródło danych i loader;
- dwa programy współrzędnych z zamkniętego alfabetu AST;
- podział kalibracja/development/holdout;
- regułę grupowania i kolejności;
- listę zakazanych kolumn;
- dokładnie trzy prymitywy rdzenia.

Kompilator nie przyjmuje dowolnego kodu Python. Wyrażenia są ograniczone do jawnego AST: `column`, `const`, działania arytmetyczne, `abs`, `log`, `log1p`, `sin`, `cos` i `wrap_pi`.

Kalibracja używa mediany i MAD wyłącznie na segmencie kalibracyjnym:

\[
z_i=\frac{{x_i-\operatorname{{median}}(x)}}{{1.4826\operatorname{{MAD}}(x)}}.
\]

Port jest wyznaczany przez dwie relacje znakowe. Powstaje wspólny czterostanowy szkielet `V4`, ale jego identyczność jest **wytworem kompilatora** i nie może być uznana za dowód wspólnego mechanizmu.

## 4. Kontrole kompilatora

Odrzucono osiem klas błędu:

1. użycie zakazanej etykiety celu;
2. modyfikację alfabetu prymitywów;
3. przejście do nieznanego stanu;
4. nakładające się splity;
5. dodatkowe niejawne pole schematu;
6. żądanie `EXTEND`;
7. wyjście ścieżki poza katalog pakietu;
8. niedozwolony opcode AST.

Wszystkie poprawne adaptery skompilowały się deterministycznie i nie dotknęły zakazanych pól.

## 5. Formalny challenge

Źródłem jest zakorzeniony automat działania grupy dihedralnej `D4` przez prawostronne mnożenie generatorami obrotu i odbicia. Obserwator rozpoznaje tylko identyczność.

Dokładny holdout ukrywa wszystkie nazwy stanów i działań. Near miss zmienia jedną krawędź. Oba automaty mają osiem minimalnych klas, dlatego prosty test liczby stanów nie potrafi ich rozdzielić.

Ewaluator buduje mapę od korzenia i wymaga zachowania:

\[
O(s)=O'(\phi(s)),
\]

\[
\phi(\delta(s,a))
=
\delta'(\phi(s),\psi(a)).
\]

Dokładny nośnik przeszedł, near miss został odrzucony. Po odpieczętowaniu odzyskane mapy były identyczne z kluczem.

## 6. Adaptery strumieniowe

### 6.1 EEG

- 14 980 ramek;
- kalibracja 8988, development 2996, holdout 2996;
- współrzędne `O1-O2` i `T7-T8`;
- `eyeDetection` jest zakazane i nie zostało użyte.

### 6.2 Białka

Z 11 lokalnych plików PDB/mmCIF wyprowadzono 1808 par kątów `phi/psi`. Splity są rozdzielone po identyfikatorze struktury, więc nie ma przejść pomiędzy białkami.

- kalibracja: 959 stanów, 955 przejść;
- development: 238 stanów, 235 przejść;
- holdout: 611 stanów, 607 przejść.

### 6.3 Woda

Użyto 2910 stanów wcześniejszego modelu rotora. Współrzędne:

\[
\operatorname{{wrap}}(\theta_L-\theta_G),
\qquad
\log(amp_L\rho_L).
\]

Podział jest ekstrapolacją względem `R_OO`: 61 grup kalibracyjnych, 20 development i 20 holdout. Poziom dowodu pozostaje `PROJECT_DERIVED`.

## 7. Semantyka runtime

Dla strumienia każdy kolejny stan tworzy symbol typowany:

```text
Qxy_TO_Quv
```

`ROUTE` wymaga tego samego `sequence_id` i rosnącej pozycji. Próba odwrócenia czasu albo przeskoku między białkami/odległościami jest blokowana.

`RECHART` stosuje odwracalne mapy afiniczne i zamianę osi. Port i współrzędne kanoniczne pozostają niezmienione.

`WRITE` wykonuje jawną zmianę jednej współrzędnej. W danych pomiarowych jest to interwencja syntetyczna na zmierzonym wejściu, nie fizyczne pobudzenie układu.

Łącznie wykonano {runtime['totals']['route_cases']} tras, {runtime['totals']['rechart_cases']} zmian chartu i {runtime['totals']['write_cases']} zapisów bez naruszeń.

## 8. Definicja empirycznej próby bisymulacji

Dokładna bisymulacja ma sens dla skończonych deterministycznych automatów. Dla danych szumowych użyto zamrożonego odpowiednika probabilistycznego.

Macierz źródłowa jest uczona wyłącznie na kalibracji EEG. Dla każdego stanu porównywane są rozkłady następnego portu przez dywergencję Jensena–Shannona. Odległość musi mieścić się w tolerancji wyprowadzonej z development EEG.

Samo podobieństwo rozkładów nie wystarcza. Dodano null bezwładności:

\[
P_0(j\mid i)=
\begin{{cases}}
p_{{stay}},&j=i,\\
\frac{{1-p_{{stay}}}}{{3}},&j\neq i.
\end{{cases}}
\]

Operator źródłowy musi mieć dodatnią, dolnie ograniczoną przewagę nad tym nullem. Zapobiega to certyfikacji dwóch układów tylko dlatego, że oba rzadko zmieniają stan.

## 9. Wyniki empiryczne

### 9.1 Kontrola dodatnia

Development EEG spełnił wszystkie kryteria. JSD wyniosła {dev['target']['source_to_holdout_distance']['mean_row_js']:.6f}, a zysk nad bezwładnością {dev['losses']['source_gain_over_persistence_bits']:.6f} bit/przejście z CI [{dev['losses']['gain_bootstrap_ci']['lower']:.6f}, {dev['losses']['gain_bootstrap_ci']['upper']:.6f}].

### 9.2 Holdout EEG

JSD wzrosła do {eeg['target']['source_to_holdout_distance']['mean_row_js']:.6f}, ponad próg {eeg['thresholds']['frozen_js_threshold']:.6f}. Przewaga nad nullem stała się ujemna. Nie certyfikowano nawet stabilności operatora w obrębie jednego zbioru EEG.

### 9.3 Białka

Białka wykazały bardzo stabilne własne przejścia: JSD kalibracja–holdout {protein['target']['internal_calibration_to_holdout_distance']['mean_row_js']:.6f}. Odległość od EEG wyniosła jednak {protein['target']['source_to_holdout_distance']['mean_row_js']:.6f}; klasyfikacja: `STABLE_TARGET_OPERATOR_MISMATCH`.

### 9.4 Woda

Woda była pozornie najbliżej progu: {water['target']['source_to_holdout_distance']['mean_row_js']:.6f} przy progu {water['thresholds']['frozen_js_threshold']:.6f}. Operator EEG przegrał jednak z nullem bezwładności, a cały bootstrap CI pozostawał poniżej zera. To jest właściwa ujemna kontrola przeciw podobieństwu wynikającemu z długich odcinków bez zmiany portu.

## 10. Interpretacja dla jądra relacyjnego

W kampanii v0.23 kolejność była traktowana jako podstawowy nośnik procesu. v0.24B pokazuje, że surowa kolejność próbek zawiera przynajmniej trzy składniki:

\[
\text{{przejście obserwowane}}
=
\text{{prawo relacyjne}}
+
\text{{bezwładność/proper time}}
+
\text{{chart i próbkowanie filaru}}.
\]

Jeżeli porównujemy całe macierze przejść, składnik czasu przebywania może dominować. Dlatego kolejny kandydat na wspólny operator musi być odporny na:

- zmianę częstości próbkowania;
- długość plateau w jednym stanie;
- nierówną zajętość portów;
- odwracalne przemapowanie chartu;
- różne skale czasu między filarami.

Najbardziej naturalnym kierunkiem jest przejście od stanów do **innowacji relacyjnych**, czyli zdarzeń zmiany i ich warunkowej kolejności, ale dopiero po zamrożeniu nulli i metryki.

## 11. Blindness i ograniczenia

Formalny challenge jest obliczeniowo zaślepiony względem ukrytej mapy. Empiryczny replay nie jest niezależnie administrowanym blindem. Identyfikatory zbiorów i część eksploracyjnych podsumowań były znane przed finalnym uruchomieniem. Dlatego wynik empiryczny ma status `POST_EXPLORATORY_PROTOCOL_SEALED_REPLAY_NOT_INVESTIGATOR_BLIND`.

Osobny wariant `4HHB + 1AKE` został zapieczętowany, lecz nie wykonany. Środowisko utrwaliło `4HHB.cif`, ale zablokowało zapis `1AKE` na warstwie MIME. Ponieważ zamrożony protokół wymagał obu wpisów, nie przeprowadzono selektywnej analizy jednego pliku. Status: `NOT_EXECUTED__EXCLUDED_FROM_GATE_AND_MECHANISM_VERDICT`.

Ponadto:

1. białka reprezentują statyczne trajektorie po szkielecie, nie dynamikę czasową;
2. woda pochodzi z modelu projektowego;
3. operator EEG jest bardzo prostym modelem Markowa pierwszego rzędu;
4. wspólny czterostanowy szkielet jest narzucony przez kompilator;
5. brak PASS nie dowodzi braku głębszego wspólnego prawa — odrzuca tylko ten zamrożony operator.

## 12. Reprodukowalność

- kompilator: 6 poprawnych adapterów;
- bramka: {gate['passed']}/{gate['total']};
- kontrole: {controls['passed']}/{controls['total']};
- obowiązki: {obligations['passed']}/{obligations['total']};
- testy automatyczne: {test_passed} passed;
- determinizm: {determinism['identical']}/{determinism['total']};
- source operator SHA‑256: `{summary['source_operator_sha256']}`;
- compiled bundle SHA‑256: `{summary['compiled_bundle_sha256']}`;
- protocol seal: `{summary['protocol_seal']}`.

## 13. Decyzja

Kompilator adapterów oraz ewaluator blind bisimulation mogą zostać przyjęte do wspólnego jądra narzędziowego MRK. Nie ma podstaw do przyjęcia zamrożonego operatora EEG jako wspólnego prawa filarów.

Następna bramka powinna odkrywać operator dopiero po jawnej eliminacji nullu bezwładności i następnie testować go na naprawdę zewnętrznym, zapieczętowanym holdoucie.
"""
write_text(ROOT / "RAPORT_MRK_v0_24B.md", report)

foundations = rf"""# Rozszerzenie fundamentów MRK po v0.24B

## F24B.1 — Kompilowalność filaru

Filar jest zgodny strukturalnie z MRK‑RIL, jeżeli jego adapter może zostać wygenerowany z deklaracji bez dodawania prymitywu do rdzenia i zachowuje round‑trip, typy, kolejność, `WRITE` oraz `RECHART`.

## F24B.2 — Dwa rodzaje bisymulacji

Należy rozróżnić:

\[
\text{{dokładną bisymulację prawa}}
\]

i

\[
\text{{statystyczną zgodność operatora na danych}}.
\]

Pierwsza jest relacją formalną na automatykach. Druga wymaga tolerancji, nulli i holdoutu.

## F24B.3 — Szkielet kompilatora nie jest mechanizmem

Jeżeli dwa adaptery zostają skompilowane do tego samego `V4` tylko dlatego, że kompilator kwantuje dwie współrzędne znakami, to:

\[
\text{{schema bisimulation}}=\text{{artefakt konstrukcyjny}}.
\]

Nie wolno z tego wnioskować o wspólnym nośniku fizycznym.

## F24B.4 — Null bezwładności

Każdy test wspólnego operatora przejść musi zawierać model zachowujący wyłącznie częstość pozostawania w tym samym stanie. Operator wspólny musi poprawiać predykcję ponad ten null.

## F24B.5 — Stabilny mismatch

Jeżeli:

\[
D(K_{{target,cal}},K_{{target,hold}})\ll
D(K_{{source}},K_{{target,hold}}),
\]

to brak transferu nie może zostać wyjaśniony samym dryfem celu. Jest świadkiem innego operatora w obrębie użytej reprezentacji.

W v0.24B warunek ten spełniły białka.

## F24B.6 — Proper time jako zmienna ukryta

Surowa macierz przejść miesza kolejność relacji z czasem przebywania w stanie. Dlatego wspólny operator powinien być określony modulo reparametryzację czasu albo na procesie innowacji.

## F24B.7 — Ujemny wynik jest częścią jądra

Bramka narzędziowa może mieć PASS, gdy poprawnie odrzuca hipotezę mechanistyczną. Werdykt metodologiczny i fizyczny muszą pozostać rozdzielone.

## Status

- kompilator adapterów: **SUPPORTED / TESTED**;
- formalny ewaluator bisymulacji: **EXHAUSTIVE PASS**;
- wspólny szkielet: **S4_SCHEMA PASS**;
- wspólny zamrożony operator EEG: **NOT CERTIFIED**;
- głębszy operator odporny na null: **OPEN**.
"""
write_text(ROOT / "FOUNDATIONS_EXTENSION_MRK_v0_24B.md", foundations)

theorem_map = rf"""# Mapa twierdzeń i granic — MRK v0.24B

| ID | Status | Treść | Wynik |
|---|---|---|---|
| T24B‑01 | EXHAUSTIVE | Dokładne nieprzezroczyste przemapowanie D4 zachowuje zakorzenioną bisymulację. | PROVED |
| T24B‑02 | EXHAUSTIVE | Jedna zmieniona krawędź może zniszczyć bisymulację przy niezmienionej liczbie klas minimalnych. | PROVED BY COUNTEREXAMPLE |
| T24B‑03 | FORMAL | Identyczny szkielet wymuszony przez kompilator nie jest dowodem wspólnego mechanizmu. | CLAIM BOUNDARY |
| T24B‑04 | MEASURED | Operator EEG przechodzi kontrolę development. | SUPPORTED |
| T24B‑05 | MEASURED | Operator EEG jest stabilny na chronologicznym holdoucie. | NOT SUPPORTED |
| T24B‑06 | MEASURED | Operator EEG przenosi się na białka. | REJECTED: STABLE MISMATCH |
| T24B‑07 | PROJECT_DERIVED | Operator EEG przenosi się na wodę ponad null bezwładności. | NOT SUPPORTED |
| T24B‑08 | OPEN | Istnieje wspólny operator fizyczny wszystkich filarów. | NOT CERTIFIED |

## No‑go 1 — kardynalność

Równa liczba stanów minimalnych nie implikuje bisymulacji.

## No‑go 2 — podobieństwo bez specyficzności

Mała dywergencja macierzy przejść nie wystarcza, jeśli prostszy null bezwładności ma niższy log‑loss.

## No‑go 3 — schema → fizyka

Wspólny typ portu i ten sam interpreter nie implikują wspólnego operatora.

## No‑go 4 — wynik ujemny → brak wszelkiej wspólności

Odrzucenie konkretnego operatora Markowa nie dowodzi braku głębszej wspólnej struktury. Ogranicza wyłącznie zamrożoną reprezentację i metrykę.
"""
write_text(ROOT / "THEOREM_MAP_PL.md", theorem_map)

readme_pl = rf"""# MRK Relational Pillar Adapter Compiler and Blind Bisimulation v0.24B

Pakiet zawiera zamrożony kompilator adapterów MRK‑RIL 1.0, formalnie zaślepioną próbę bisymulacji oraz test bezrefitowego transferu operatora EEG na EEG holdout, białka i wodę.

## Werdykt

```text
{verdict}
```

Kompilator, runtime i formalny evaluator przeszły. Wspólny mechanizm nie został certyfikowany.

## Uruchomienie

Linux:

```bash
./START_LINUX.sh
```

Windows PowerShell:

```powershell
.\START_WINDOWS.ps1
```

Minimalne uruchomienie:

```bash
python RUN_ANALYSIS.py
python RUN_TESTS.py
python RUN_GATE.py
```

## Najważniejsze pliki

- `MRK_v0_24B_WYNIK_GLOWNY_PL.md` — wynik główny;
- `RAPORT_MRK_v0_24B.md` — pełny raport;
- `spec/adapter_source.schema.json` — schemat kompilatora;
- `src/adapter_compiler.py` — kompilator;
- `src/bisimulation.py` — ewaluator;
- `results/empirical_transfer.json` — pełne wyniki;
- `config/protocol_seal.json` — zamrożenie protokołu.

## Granica

Formalny challenge jest zaślepiony względem ukrytego izomorfizmu. Część empiryczna jest zapieczętowanym replayem po eksploracji, nie niezależnym blindem.
"""
write_text(ROOT / "README_PL.md", readme_pl)

readme_en = rf"""# MRK Relational Pillar Adapter Compiler and Blind Bisimulation v0.24B

This package freezes a declarative MRK‑RIL 1.0 adapter compiler, validates an exact blind bisimulation evaluator on an opaque D4 challenge, and tests a frozen EEG transition operator on EEG, protein-backbone and project-derived water holdouts without target refitting.

Verdict:

```text
{verdict}
```

The compiler, runtime and formal evaluator pass. A common cross-pillar physical mechanism is **not certified**. Empirical replays are protocol-sealed after exploratory exposure and are not independently investigator-blind.
"""
write_text(ROOT / "README.md", readme_en)

# Detailed docs
DOCS = {
"00_EXECUTIVE_SUMMARY_PL.md": rf"""# Podsumowanie wykonawcze

v0.24B zamraża kompilator adapterów i potwierdza dokładny evaluator blind bisimulation. Sześć adapterów skompilowano, osiem błędnych odrzucono, a wspólny runtime wykonał {runtime['totals']['route_cases']} tras bez naruszeń.

Formalny opaque D4 został zaakceptowany, pojedyncza mutacja krawędzi odrzucona. Zamrożony operator EEG przeszedł development, ale nie przeszedł EEG holdout, białek ani wody. Wspólny mechanizm pozostaje niecertyfikowany.
""",
"01_PROTOCOL_AND_BLINDNESS_PL.md": rf"""# Protokół i zaślepienie

Protocol seal: `{summary['protocol_seal']}`.

Formalna część jest obliczeniowo ślepa na ukrytą mapę. Klucz znajduje się w `unblind/` i nie jest objęty wejściem ewaluatora ani sealem protokołu.

Część empiryczna ma status `{emp['blindness_disclosure']}`. Dane i część eksploracyjnych statystyk były znane, dlatego nie ma roszczenia do niezależnego blindu.

W `docs/archived_protocol_attempt/` zachowano niewykonaną wcześniejszą wersję protokołu zewnętrznego holdoutu. Nie uczestniczy ona w wynikach.
""",
"02_ADAPTER_COMPILER_PL.md": """# Kompilator adapterów

Kompilator waliduje ścisły schema contract, sprawdza split, blokuje przeciek etykiet, wylicza robust calibration tylko na kalibracji i tworzy adapter MRK‑RIL. Nie wykonuje arbitralnego kodu z deklaracji. Każdy wynik ma canonical SHA‑256 receipt.

Wspólny szkielet `Q00…Q11` jest warstwą pośrednią, nie twierdzeniem ontologicznym.
""",
"03_FORMAL_BLIND_BISIMULATION_PL.md": rf"""# Formalna blind bisimulation

Opaque exact: `{formal['pre_unblind']['exact']['classification']}`.

Near miss: `{formal['pre_unblind']['near_miss']['classification']}`.

Oba nośniki mają po osiem klas minimalnych. Dopiero pełny warunek zachowania wyjść i przejść odróżnia je. Po unblind odzyskane mapy stanów i działań były zgodne z kluczem.
""",
"04_RUNTIME_CONFORMANCE_PL.md": rf"""# Konformancja runtime

- round‑trip: {runtime['totals']['roundtrip_cases']};
- `ROUTE`: {runtime['totals']['route_cases']};
- `RECHART`: {runtime['totals']['rechart_cases']};
- `WRITE`: {runtime['totals']['write_cases']};
- naruszenia: {runtime['total_violations']}.

Odwrócona kolejność i przejścia między niezależnymi sekwencjami są blokowane typami runtime.
""",
"05_EEG_SOURCE_OPERATOR_PL.md": rf"""# Operator źródłowy EEG

Operator jest macierzą Markowa 4×4 z wygładzaniem Dirichleta 0.5, wyuczoną wyłącznie na 8987 przejściach kalibracyjnych EEG. Development ustalił próg JSD {dev['thresholds']['frozen_js_threshold']:.6f}. Hash operatora: `{summary['source_operator_sha256']}`.

Kolumna `eyeDetection` jest zakazana przez kontrakt i kontrolę ujemną.
""",
"06_PROTEIN_ADAPTER_PL.md": rf"""# Adapter białek

Z 11 struktur wyprowadzono 1808 par `phi/psi`. Podział grupowy nie miesza struktur pomiędzy kalibracją, development i holdoutem. Własny operator białek jest stabilny, lecz niezgodny z EEG: JSD cross-pillar {protein['target']['source_to_holdout_distance']['mean_row_js']:.6f}, JSD wewnętrzna {protein['target']['internal_calibration_to_holdout_distance']['mean_row_js']:.6f}.
""",
"07_WATER_ADAPTER_PL.md": rf"""# Adapter wody

Dane są wynikiem wcześniejszego modelu rotora i mają poziom `PROJECT_DERIVED`. JSD względem EEG wyniosła {water['target']['source_to_holdout_distance']['mean_row_js']:.6f}, blisko progu, ale null bezwładności był lepszy o {-water['losses']['source_gain_over_persistence_bits']:.6f} bit/przejście. Ta kontrola zapobiegła fałszywemu PASS.
""",
"08_EMPIRICAL_BISIMULATION_CRITERION_PL.md": """# Kryterium empirycznej bisymulacji

PASS wymaga równocześnie: małej odległości operatorów, przewagi nad zamrożonym nullem bezwładności oraz wyniku bliskiego operatorowi kalibrowanemu na celu. Kryteria są łączone koniunkcją; nie można kompensować braku specyficzności małą JSD.
""",
"09_CROSS_PILLAR_RESULTS_PL.md": rf"""# Wyniki międzyfilarowe

| Cel | Klasyfikacja |
|---|---|
| EEG development | `{dev['classification']}` |
| EEG holdout | `{eeg['classification']}` |
| białka | `{protein['classification']}` |
| woda | `{water['classification']}` |

Wspólny mechanizm: `NOT_CERTIFIED`.
""",
"10_NEGATIVE_CONTROLS_PL.md": rf"""# Kontrole ujemne

{controls['passed']}/{controls['total']} kontroli przeszło. Obejmują przeciek etykiet, zmianę prymitywów, błędne typy, overlap splitu, path escape, niedozwolony AST, single-edge near miss, odwrócenie czasu, przejście między sekwencjami oraz null bezwładności.
""",
"11_CLAIMS_LEDGER_PL.md": """# Ledger roszczeń

- formalny D4: walidacja ewaluatora, nie model fizyczny;
- EEG: dane zmierzone, ale replay nie jest investigator-blind;
- białka: eksperymentalne współrzędne struktur, lecz ścieżka po szkielecie nie jest czasem fizycznym;
- woda: dane projektowe, nie niezależny pomiar;
- wspólny operator: niecertyfikowany.
""",
"12_REPRODUCIBILITY_PL.md": """# Reprodukowalność

`RECOMPUTE_ALL.py` uruchamia analizę, raporty, figury, testy, certyfikat determinizmu, drzewo plików i manifest. `VERIFY_MANIFEST.py` sprawdza każdy SHA‑256. Seeds i liczba replik bootstrapu są zamrożone w `config/frozen_protocol.json`.
""",
"13_NEXT_GATE_PL.md": """# Następna bramka

Proponowany identyfikator:

```text
MRK_RELATIONAL_NULL_RESISTANT_OPERATOR_DISCOVERY_AND_PREREGISTERED_EXTERNAL_HOLDOUT_v0_24C
```

Należy jawnie oddzielić operator innowacji od czasu przebywania, porównać prawa modulo odwracalne charty i próbkowanie, a następnie zamrozić wszystko przed dostępem do zewnętrznego holdoutu.
""",
"14_DATA_PROVENANCE_PL.md": """# Pochodzenie danych

- EEG: kopia zbioru odziedziczona z v0.24A;
- białka: 11 lokalnych plików PDB/mmCIF z archiwum projektu;
- woda: `COHERENCE_ROTOR_v1` z archiwum projektu.

Szczegółowe SHA‑256 znajdują się w receipts kompilatora i manifeście pakietu.
""",
"15_POSTHOC_NEXT_GATE_NOTE_PL.md": """# Notatka post-hoc — nie jest wynikiem bramki

Po zamknięciu protokołu sprawdzono eksploracyjnie, czy przejście od portów do akcji `a_t=p_t XOR p_(t+1)` usuwa problem bezwładności. Nie usunęło: cross-pillar JSD operatora akcji EEG wyniosła około 0.095 dla białek i 0.054 dla wody; po odrzuceniu `KEEP` wzrosła odpowiednio do około 0.142 i 0.157.

Wniosek do projektowania v0.24C: samo przejście na symbole zmiany nie wystarcza. Potrzebny jest operator niezmienniczy względem skali czasu, zajętości portów i chartu, a jego definicja musi zostać zamrożona przed nowymi danymi.
""",
}
for filename, content in DOCS.items():
    write_text(ROOT / "docs" / filename, content)

# Examples
write_text(ROOT / "examples/adapter_source_minimal.json", """{
  "schema_version": "MRK-RIL-ADAPTER-SOURCE-1.0",
  "adapter_id": "EXAMPLE_STREAM",
  "pillar": "example",
  "kind": "relational_stream",
  "evidence_level": "SYNTHETIC",
  "claims_boundary": "Example only.",
  "core_primitives": ["ROUTE", "WRITE", "RECHART"],
  "requests_extend": false,
  "source": {"loader": "csv", "path": "data/example.csv", "provenance_id": "EXAMPLE"},
  "coordinate_names": ["x", "y"],
  "coordinates": [{"op": "column", "name": "x"}, {"op": "column", "name": "y"}],
  "calibration": {"center": "median", "scale": "mad"},
  "split": {"mode": "rows", "calibration": [0, 10], "development": [10, 15], "holdout": [15, 20], "split_status": "EXAMPLE"},
  "sequence": {"group_column": null, "order_column": null},
  "forbidden_columns": ["target"]
}
""")
write_text(ROOT / "examples/MRK_RIL_runtime_example.ril", """RECHART AFFINE
ROUTE Q00_TO_Q01
WRITE PULSE_0 delta=2.0
RECHART IDENTITY
""")

# Data registry
rows = []
for path in [ROOT / "data/EEG_Eye_State.arff", ROOT / "data/protein_backbone_torsions.csv", ROOT / "data/water_rotor_state.csv"]:
    rows.append(f"{path.name},{path.stat().st_size},{sha256_file(path)}")
write_text(ROOT / "data/SOURCE_REGISTRY.csv", "file,bytes,sha256\n" + "\n".join(rows) + "\n")
write_text(ROOT / "data/DATA_PROVENANCE.md", DOCS["14_DATA_PROVENANCE_PL.md"])

print("reports_generated=22")
