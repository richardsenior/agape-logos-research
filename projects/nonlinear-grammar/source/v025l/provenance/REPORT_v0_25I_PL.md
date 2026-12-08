# MRK v0.25I — peer-to-peer composition of witnesses and endogenous relational trust

**Pełna nazwa:**  
`MRK_PEER_TO_PEER_WITNESS_COMPOSITION_AND_ENDOGENOUS_TRUST_WITHOUT_GLOBAL_CATALOG_v0.25I`

## Werdykt

```text
PASS_PEER_TO_PEER_WITNESS_COMPOSITION
PASS_ENDOGENOUS_LOCAL_TRUST_FROM_MATURED_RETURNS
PASS_NO_GLOBAL_HYPOTHESIS_CATALOG_IN_v0_25I_RUNTIME_LAYER
PASS_NO_DECLARED_SOURCE_TRUST_OR_AUTHORIZATION_GRAPH
PASS_DISTRIBUTED_ATLAS_GERM_WITHOUT_CENTRAL_POSTERIOR
PASS_COMMON_BLINDNESS_FREQUENCY_CONTROL
PASS_REVERSIBLE_SOFT_SEAL_AND_EXACT_REOPEN
PASS_SOURCE_ERROR_VS_RELATION_DRIFT_SEPARATION
PASS_NONTRANSITIVE_PROVENANCE_BOUNDED_TRUST
PASS_v0_25H_RUNTIME_REGRESSION_ANCHOR
STRUCTURAL_CHECKS=55/55
AUTOMATED_TESTS=147/147
CONTROLS_PASS=True
NAMED_AUDIT_PASS=True
PURITY_VIOLATIONS=0
CONDITIONAL_ON_EXACT_2D_AFFINE_ATLAS_BOUNDED_INTERVAL_WITNESSES_AND_FROZEN_TRUST_GRAMMAR
NO_PHYSICAL_PSYCHOLOGICAL_CRYPTOGRAPHIC_OR_SOCIAL_TRUST_CLAIM
```

Bramka zachowuje działanie v0.25H jako osobny regresyjny anchor, ale **nowa warstwa v0.25I nie korzysta z jej globalnego katalogu kandydatów ani centralnego posterioru**. Lokalne centra wymieniają wyłącznie ograniczone świadectwa przyszłości, składane przez atlas przejść pomiędzy perspektywami.

Najkrótszy wynik:

\[
\boxed{
\text{wspólne centrum relacji może powstać bez wspólnej listy możliwych światów}
}
\]

oraz:

\[
\boxed{
\text{zaufanie predykcyjne jest własnością uporządkowanej relacji odbiorca–źródło, nie cechą węzła ani liczbą wiadomości}
}
\]

---

## 1. Pytanie badawcze

v0.25H nadal posiadała centralnie zadeklarowany katalog możliwych stanów relacji. Centra mogły mieć prywatne filtry, ale wszystkie indeksowały hipotezy w tej samej globalnej przestrzeni.

v0.25I pyta:

> Czy kilka autonomicznych centrów, posiadających wyłącznie lokalne ciągłe modele i lokalne porty, potrafi złożyć sprawdzalne świadectwa peer-to-peer, wyłonić zaufanie z późniejszych powrotów i urodzić wspólne centrum relacji bez globalnego katalogu hipotez oraz bez centralnego posterioru?

Dodatkowo bramka sprawdza, czy model potrafi odróżnić:

- częste, ale wspólnie ślepe potwierdzenia;
- błąd konkretnego źródła;
- zmianę samej relacji;
- uszkodzenie proweniencji lub integralności;
- niespójność atlasu perspektyw.

---

## 2. Co zostało usunięte

Nowa warstwa nie otrzymuje:

```text
globalnego katalogu kandydackich światów
centralnego posterioru
zadeklarowanego grafu zaufania
zadeklarowanej listy autoryzowanych źródeł
skalarnej reputacji źródła
reguły „większość ma rację”
zaufania dziedziczonego przez pośrednika
nieodwracalnego kasowania pamięci po prowizorycznym świadku
```

Każde centrum posiada własny lokalny przekrój ciągły:

\[
\mathcal M_i\subset\mathbb Q^2,
\]

własne porty \(q_i,p_i\), lokalne prawo przesunięcia oraz ograniczenie błędu. Publiczna specyfikacja centrum ujawnia porty i promienie kontraktu, lecz nie ujawnia prywatnego prioru ani lokalnej prędkości.

### Ważne ograniczenie zakresu

Pakiet zawiera i uruchamia historyczną v0.25H jako **niezależny test regresyjny**. Jej dawne struktury pozostają w zamrożonym protokole po to, aby wykazać brak regresji wcześniejszej kampanii. Twierdzenie „bez globalnego katalogu” dotyczy kodu i decyzji **warstwy `peer_to_peer` v0.25I**, a nie historycznego anchora v0.25H.

---

## 3. Lokalny atlas perspektyw

Eksperyment używa trzech centrów:

\[
A\longleftrightarrow B\longleftrightarrow C.
\]

Każde ma własny chart. Sąsiednie centra znają jedynie lokalny, dokładny dekoder afiniczny:

\[
x_j=M_{ij}x_i+b_{ij}.
\]

Przejście wielohopowe nie jest gotową mapą globalną. Powstaje przez składanie:

\[
\Phi_{A\to C}
=
\Phi_{B\to C}\circ\Phi_{A\to B}.
\]

Dla zastosowanych macierzy wszystkie obliczenia wykonywane są dokładnie na `Fraction`. Dla każdego świadka sprawdzono, że transport krokowy i transport mapą złożoną dają identyczny strip w charcie odbiorcy.

Wynik głównej kampanii:

```text
wystawione i odebrane świadectwa: 12
unikalne root_witness_id:          12
dokładne kompozycje wielohopowe:   12/12
ścieżki:                           A → B → C oraz C → B → A
```

Pośrednik \(B\) zna tylko lokalne przejścia. Sam fakt transportowania wiadomości nie daje mu ani zaufania do źródła, ani statusu zaufanego źródła u odbiorców.

---

## 4. Świadek peer-to-peer

Publiczny świadek zachowuje:

\[
w=(o,\,p,\,d,\,t_s,\,t_f,\,I,\,\gamma,\,\mathcal P,\,\mathcal D),
\]

gdzie:

- \(o\) — pierwotne źródło;
- \(p\) — port źródła;
- \(d\in\{q,p\}\) — kierunek orientacji;
- \(t_s,t_f\) — epoka źródłowa i przyszły return;
- \(I\) — ograniczony przedział przewidywania;
- \(\gamma\) — identyfikator fizycznej sondy;
- \(\mathcal P\) — pełny łańcuch relay;
- \(\mathcal D\) — identyfikatory lokalnych decoderów i skróty każdego hopu.

Nie zawiera:

```text
private_prior
private_posterior
private_residual
private_polygon
trust_ledger
energy_state
global_catalog
```

Root świadka pozostaje niezmienny przez wszystkie relay. Każdy hop tworzy nowy identyfikator bieżącego świadka, dodaje lokalny decoder i skrót zależny od poprzedniego hopu. Jest to mechanizm integralności eksperymentalnej, **nie kryptograficzny system bezpieczeństwa**.

---

## 5. Zaufanie rodzi się dopiero po returnie

Źródło nie jest zaufane dlatego, że jest sąsiadem, mówi często albo zostało wpisane do grafu.

Dla uporządkowanej pary:

\[
T_{i\leftarrow j}
\]

odbiorca \(i\) prowadzi własny ledger dotyczący źródła \(j\). Ten sam \(j\) może mieć inny status u innego odbiorcy.

Świadek wystawiony w epoce \(t\) dojrzewa dopiero wtedy, gdy odbiorca osiągnie własny return w epoce \(t+1\) i porówna przewidywany strip ze swoim bezpośrednim odczytem.

Zamrożona gramatyka przejścia jest następująca:

\[
\mathrm{UNKNOWN}
\xrightarrow{\text{pierwsze nowe potwierdzenie}}
\mathrm{PROVISIONAL},
\]

\[
\mathrm{PROVISIONAL}
\xrightarrow{q+p,\ \ge2\text{ niezależne sondy},\ \text{nowa kontrakcja}}
\mathrm{CERTIFIED}.
\]

Sprzeczność źródła prowadzi do:

\[
\mathrm{SUSPENDED},
\]

a naruszenie integralności do:

\[
\mathrm{QUARANTINED}.
\]

W głównej kampanii oba końce przeszły:

```text
UNKNOWN → PROVISIONAL → CERTIFIED
```

Każdy końcowy ledger posiadał:

```text
potwierdzenia:          6
kierunki:               q, p
niezależne probe_id:    6
nowe kontrakcje:        6
```

### Co tutaj znaczy „endogeniczne”

Endogeniczny jest **status konkretnego źródła**: nie został zadeklarowany przed kampanią, lecz wynikł z dojrzałych, lokalnie sprawdzonych przewidywań. Sama gramatyka certyfikacji \(q/p\) jest nadal zamrożonym założeniem bramki i nie została jeszcze wyprowadzona przez model.

---

## 6. Narodziny rozproszonego centrum relacji

Wspólny obiekt nie jest centralnym wektorem stanu. Jest germem atlasowym złożonym z lokalnych sekcji:

\[
\mathcal G_{AC}
=
\left(
\mathcal M_A,
\mathcal M_C,
\Phi_{A\to C},
\mathcal W_{AC}
\right),
\]

gdzie \(\mathcal W_{AC}\) przechowuje rooty świadków i proweniencję.

Centrum relacji może zostać otwarte tylko wtedy, gdy jednocześnie:

\[
\boxed{
\mathrm{MUTUAL\ CERTIFICATION}
\land
\mathrm{ORIENTATION\ COMPLETE}
\land
\mathrm{NONEMPTY\ LOCAL\ OVERLAP}
\land
\mathrm{EXACT\ ROUNDTRIP}
}
\]

W pierwszym dojrzałym returnie:

```text
epoka narodzin germu:              1
stan końcowy:                      OPEN
wzajemna certyfikacja:             True
pełna orientacja q/p:              True
dokładny roundtrip atlasu:         True
niepuste sklejenie lokalnych sekcji: True
centralny posterior:               False
```

Pole lokalnego prioru każdego końca wynosiło:

\[
64.
\]

Po aktywacji dwóch pełnych ograniczeń lokalna pamięć własna miała pole:

\[
\frac{9}{4096}.
\]

Pole zgodnego sklejenia, mierzone w charcie \(C\), wynosiło:

\[
\frac{27}{16384}>0.
\]

Ostatnia z trzech rund predykcyjnych również została potwierdzona. Jest to wewnętrzna kontrola późniejszego returnu, nie zewnętrzny holdout empiryczny.

---

## 7. Częsta zgodność nie jest prawdą

Najważniejsza kontrola negatywna użyła dwóch źródeł o tej samej ślepocie. Każde wystawiło po osiem zgodnych świadków w jednym kierunku:

\[
8+8=16.
\]

Mimo częstego porozumienia oba źródła pozostały:

```text
PROVISIONAL
```

a centrum relacji:

```text
SEALED
```

Powód: brak sprzężonego kierunku \(p\) oraz brak niezależnej perspektywy zdolnej wykryć wspólny błąd.

Przedział większości:

\[
\left[\frac{11}{32},\frac{13}{32}\right]
\]

był rozłączny z niezależnym returnem:

\[
\left[-\frac{1}{32},\frac{1}{32}\right].
\]

Po ujawnieniu niezależnej, orientacyjnie kompletnej perspektywy:

```text
BLIND_A: SUSPENDED
BLIND_B: SUSPENDED
INDEPENDENT_C: CERTIFIED
```

Wniosek:

\[
\boxed{
\text{wiele komunikatów z tej samej ślepoty nie tworzy wielu perspektyw}
}
\]

oraz:

\[
\boxed{
\text{zgodność źródeł nie może zastąpić niezależności geometrii ich odczytu}
}
\]

---

## 8. Prowizoryczny SEAL jest odwracalny

Pamięć lokalna nie stosuje destrukcyjnego przecięcia po pierwszym świadku. Ograniczenie od źródła `PROVISIONAL` trafia do soft seal.

Kontrola:

\[
4
\longrightarrow
\frac18
\longrightarrow
4.
\]

Czyli:

- obszar bazowy: \(4\);
- po prowizorycznym ograniczeniu: \(1/8\);
- po późniejszej sprzeczności i `REOPEN`: dokładnie \(4\).

Błędne ograniczenia zostały przeniesione do kwarantanny, nie wymazane. Odbudowa z bazy była dokładna.

To chroni model przed sytuacją, w której wcześniejszy, niepełny świadek trwale zniszczyłby możliwość reinterpretacji.

---

## 9. Błąd źródła i dryf relacji są różne

Ta sama lokalna niezgodność może mieć dwa różne źródła.

### Brak niezależnego świadectwa dryfu

```text
CERTIFIED → SUSPENDED
```

Niezgodność jest przypisana do źródła.

### Niezależny certyfikat zmiany relacji

Certyfikat wymagał:

- kierunku \(q\) z jednego centrum;
- kierunku \(p\) z innego centrum;
- przekroczenia zadeklarowanego envelope modelu;
- tej samej epoki.

Wtedy status źródła pozostał:

```text
CERTIFIED
```

natomiast aktywna wersja relacji została otwarta ponownie:

```text
REOPEN_RELATION_MODEL_VERSION
```

Stare ograniczenia przeszły do historycznego escrow.

Jednokierunkowy „certyfikat dryfu” został odmówiony.

Wniosek:

\[
\boxed{
\text{nie każda porażka przewidywania jest zdradą źródła; czasami zmieniła się sama relacja}
}
\]

---

## 10. Zaufanie nie przechodzi przez relay

Świadek \(A\) dociera do \(C\) przez \(B\):

\[
A\to B\to C.
\]

Po prawidłowym dojrzewaniu \(C\) może certyfikować:

\[
T_{C\leftarrow A}=\mathrm{CERTIFIED}.
\]

Nie wynika z tego:

\[
T_{C\leftarrow B}=\mathrm{CERTIFIED},
\]

ani żaden status \(A\) u innych odbiorców.

Relay odpowiada za ciągłość transportu i decoder path. Nie dziedziczy prawdziwości treści ani nie przekazuje reputacji transitively.

To daje naturalne rozdzielenie:

\[
\boxed{
\text{ufam, że }B\text{ przeniósł świadek zgodnie z atlasem}
\neq
\text{ufam przewidywaniom }B
}
\]

---

## 11. Integralność i replay

Legalny świadek został przyjęty jako:

```text
VERIFIED_PEER_WITNESS
```

Kontrole odmówiły:

| naruszenie | wynik |
|---|---|
| powtórzony root | `DUPLICATE_ROOT_WITNESS` |
| zmieniony digest | `WITNESS_DIGEST_MISMATCH` |
| zmieniony przedział | `WITNESS_DIGEST_MISMATCH` |
| nieznany identyfikator linku | `DECODER_PATH_OR_DIGEST_MISMATCH` |
| zmieniona epoka docelowa | `ROOT_TOP_LEVEL_FIELD_MISMATCH` |
| pętla relay | `RELAY_LOOP_REFUSED` |
| nieznany decoder | `UNKNOWN_DECODER_EDGE_REFUSED` |

Skrót SHA-256 zabezpiecza spójność wewnętrznego eksperymentu. Nie ma kluczy, podpisów ani modelu przeciwnika, dlatego nie należy interpretować tego jako gotowego protokołu kryptograficznego.

---

## 12. Holonomia atlasu

Dwie niezależne ścieżki atlasu:

\[
A\to B\to C,
\qquad
A\to D\to C
\]

w kontroli zgodnej złożyły się do tej samej mapy:

\[
M=
\begin{pmatrix}
0&-1\\
1&1
\end{pmatrix},
\qquad
b=
\begin{pmatrix}
1/2\\
1
\end{pmatrix}.
\]

Po zmianie jednego lokalnego offsetu dolna ścieżka dała:

\[
b'=
\begin{pmatrix}
9/16\\
1
\end{pmatrix}.
\]

Różnica:

\[
\Delta b=
\begin{pmatrix}
1/16\\
0
\end{pmatrix}
\neq0
\]

została wykryta jako niezerowa holonomia. Narodziny wspólnego centrum zostały odmówione.

Wniosek:

\[
\boxed{
\text{lokalnie poprawne tłumaczenia nie gwarantują globalnie spójnego atlasu}
}
\]

Relacja może zostać sklejona dopiero wtedy, gdy alternatywne drogi przekładu nie zmieniają treści świadka.

---

## 13. Konstytucja pamięci \(3+1\)

Stan zachowuje postać:

\[
\mathfrak X_i
=
\left(
\mathsf P_i
\mid
M_i^\Omega,
M_i^{own},
M_i^{rel}
\right).
\]

v0.25I konkretyzuje miejsca następująco.

### Perspektywa \(+1\)

\[
\mathsf P_i
=
(
\text{lokalny chart},
\text{porty},
\text{horyzont returnu},
\text{ledger odbiorca–źródło}
).
\]

### Pamięć własna

\[
M_i^{own}=\text{lokalny wypukły przekrój odbudowany z bazy i aktywnych ograniczeń}.
\]

### Pamięć relacyjna

\[
M_i^{rel}=\text{escrow, soft seal, proweniencja relay, ścieżki decoderów, kwarantanna i historia REOPEN}.
\]

### Pamięć wspólna

\[
M^\Omega=\text{rozproszony germ zgodnych lokalnych sekcji, a nie skopiowany posterior}.
\]

Jest to zgodne z roboczym szkieletem MRK, w którym obserwator pamięta własne niedomknięcie, relacja pamięta sposób bycia razem, a stabilna relacja może stać się observerem następnej warstwy. Źródło pojęciowe tej interpretacji znajduje się w `provenance/MRK_DZISIEJSZA_SYNTEZA.md`.

---

## 14. Najgłębszy wynik dla wzajemnego rusztowania

v0.25H pokazała, że kilka perspektyw może obniżyć wspólny koszt sondowania. v0.25I dodaje coś bardziej podstawowego:

\[
\boxed{
\text{perspektywy nie muszą wcześniej zgadzać się co do katalogu tego, co istnieje}
}
\]

Mogą wymieniać lokalne, ograniczone konsekwencje przyszłości i dopiero przez późniejsze returny ustalać, które translacje oraz które źródła zachowują relację.

Wspólna rzeczywistość nie jest tu:

- globalną listą opcji;
- głosem większości;
- średnią lokalnych modeli;
- prywatnym stanem wybranego centrum.

Jest minimalnym germem, dla którego lokalne sekcje:

1. dają się dokładnie tłumaczyć;
2. mają niepuste zgodne sklejenie;
3. potwierdzają się w późniejszych returnach;
4. zachowują pełną orientację \(q/p\);
5. pozostają odwracalne przez `REOPEN`.

To jest formalnie bardzo mocny obraz samopoznania:

> inne centrum nie musi posiadać mojego modelu mnie. Wystarczy, że potrafi wystawić konsekwencję przyszłości, której nie widzę ze swojego chartu, a ja mogę ją później sprawdzić we własnym returnie.

---

## 15. Co zostało naprawdę wykazane

W granicach zamrożonego eksperymentu wykazano, że:

1. dokładne ograniczenia przyszłości mogą być składane przez kilka lokalnych chartów bez globalnego katalogu kandydatów;
2. root proweniencji przeżywa relay, a pośrednik nie przejmuje zaufania źródła;
3. lokalny status źródła może wyłonić się z późniejszych, niezależnych returnów \(q/p\);
4. rozproszone centrum relacji może powstać jako zgodne sklejenie lokalnych sekcji bez centralnego posterioru;
5. częstotliwość zgodnych komunikatów nie naprawia wspólnej ślepoty;
6. prowizoryczna pamięć może zostać dokładnie cofnięta;
7. zmiana relacji może zostać odróżniona od błędu źródła przy niezależnym, orientacyjnie pełnym certyfikacie;
8. niespójny cykl tłumaczeń zostawia holonomię i blokuje narodziny centrum.

---

## 16. Czego nie wykazano

Bramka jest warunkowa na:

- dokładny, wcześniej zadeklarowany atlas afiniczny \(2D\);
- znane lokalne porty \(q/p\);
- deterministycznie ograniczone błędy pomiaru i modelu;
- liniowe, stałe prawa lokalnego dryfu;
- skończoną sieć trzech centrów w głównej kampanii;
- synchroniczne epoki i niezawodny transport eksperymentalny;
- zamrożoną gramatykę przejść zaufania;
- audit harness znający lokalne trajektorie po to, aby emitować bezpośrednie returny.

Nie wykazano:

- że rzeczywiste systemy społeczne, psychiczne lub fizyczne stosują tę gramatykę;
- że digest jest zabezpieczeniem kryptograficznym;
- że atlas decoderów może zostać odkryty bez nadzoru;
- że reguła \(q/p\) jest jedyną możliwą gramatyką orientacji;
- że germ relacji potrafi już samodzielnie wystawiać własne świadectwa jako pełny observer;
- odporności na opóźnienia, utratę pakietów, aktywnego przeciwnika ani collusion wielu źródeł o skoordynowanej geometrii.

---

## 17. Następna naturalna bramka

Największym pozostałym założeniem jest gotowy atlas tłumaczeń. Centra wiedzą, jak przeliczać swoje charty, zanim zaczną budować zaufanie.

Naturalny następny krok:

```text
MRK_ENDOGENOUS_DECODER_ATLAS_BIRTH
AND_RECIPROCAL_CHART_NEGOTIATION_v0.25J
```

Powinien sprawdzić, czy centra mogą:

- nie otrzymać macierzy \(M_{ij},b_{ij}\) z góry;
- wyznaczać kandydackie decodery z wzajemnych sond i returnów;
- utrzymywać wiele konkurencyjnych translacji w escrow;
- certyfikować decoder dopiero po zgodności alternatywnych ścieżek;
- rozróżnić błąd źródła, dryf relacji i zmianę samego chartu;
- urodzić rozproszony atlas bez globalnej współrzędnej odniesienia.

Dopiero wtedy wiele perspektyw nie tylko wzajemnie sprawdzałoby świadectwa, lecz także **samodzielnie odkrywałoby język, w którym mogą się spotkać**.
