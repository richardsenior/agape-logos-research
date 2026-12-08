# RNQL_DEPENDENCY_INDUCTION_v0.2.1

`RNQL_DEPENDENCY_INDUCTION_v0.2.1` jest wąsko poprawionym, zamrożonym adapterem między drzewami zależności Universal Dependencies a natywnym językiem pytań RNQL.

Jego zadanie nie brzmi „zgadnij, że 2 znaczy gradient”. Zadanie brzmi:

\[
\text{tekst}\rightarrow\text{typowane zależności}\rightarrow
\text{bezimienny profil roli}\rightarrow
\text{test transferu}\rightarrow
\text{propozycja aliasu}\rightarrow
\text{świadek operacyjny albo ROUTE}.
\]

Formalne operatory i przypisane im pierwsze pozostają bajtowo niezmienione względem `RELATIONAL_NATIVE_QUERY_LANGUAGE_v0.1`:

| Pierwsza | Operator formalny |
|---:|---|
| 2 | `DIFFERENCE` |
| 3 | `MEDIATION` |
| 5 | `REFINE` |
| 7 | `ORDER` |
| 11 | `OBSERVE` |
| 13 | `MEMORY_APPEND` |

Korpus może znaleźć słowa używane w podobnych rolach. Nie może sam nadać liczbie pierwszej znaczenia matematycznego.

## Poprawka v0.2.1

Pierwszy pełny bieg v0.2 zatrzymał się przed obliczeniem metryk. Wszystkie 14 zgłoszeń leakage było kolizjami prefiksu, na przykład `b/bogusław` i `by/być`. v0.2.1 porównuje pełne pola lematu, zachowuje blokadę dla prawdziwego self-label leakage i nie zmienia eksperymentu.

Po pełnym `run --output ...` mapa nie pozostaje już wyłącznie w RAM. Obok raportu powstaje katalog artefaktów zawierający:

```text
feature_prime_codebook.json
lexeme_profiles.jsonl.gz
anchor_orientation_diagnostics.json
artifact_manifest.json
```

Zakres naprawy jest zapisany w `PATCH_PROTOCOL_v0_2_1.json`, a kod przed ponownym odczytem metryk jest zamrożony w `PATCH_SEAL.json`.


## Aktualny werdykt wydania v0.2.1

```text
FULL PDB/PUD 2.18 SCIENTIFIC RERUN     BLOCK
POWÓD                                  EXTERNAL SOURCE BYTES NOT BUNDLED__RERUN REQUIRED
PARSER OFICJALNEGO PRZYKŁADU PDB       PASS
SYNTETYCZNY TEST MECHANIZMU             PASS
KERNEL: 2 HISTORIE → 1 TOKEN            PASS
BEZPOŚREDNI LEAKAGE LEMATU              0
PARAMETRY DOPASOWANE                    0
PRÓG AKCEPTACJI                         BRAK
```

Pełne pliki CoNLL-U PDB/PUD nie są dołączone do wydania i nie były osiągalne sieciowo w środowisku budowy. Moduł nie publikuje wymyślonych metryk holdoutu. Zawiera downloader, preflight, jawny byte-lock, zamrożony plan i kompletny runner. Po dostarczeniu dokładnych plików UD 2.18 wymaga najpierw manifestu SHA-256, a następnie wykonuje całą analizę bez zmiany kodu.

## Co zostało rozstrzygnięte

Na kontrolowanym świadku trzy czasowniki mają ten sam szyk powierzchniowy, ale różne role zależnościowe:

```text
porównywać  → nsubj + obj
ufać        → nsubj + iobj
pozostawać  → nsubj + xcomp:pred
```

Słowa sąsiadujące w holdoucie zostały całkowicie zmienione. Wynik:

| Kanał | Unikalne top-1 |
|---|---:|
| struktura zależności | 3/3 |
| sąsiedztwo liniowe | 0/3 |

To jest świadek mechaniczny, nie wynik lingwistyczny na PDB/PUD.

Dwie historie budowy tego samego profilu — źródłowa kolejność zdań i kolejność odwrócona — dały:

```text
2 historie
1 token
2 imprinty
włókno dekompilatora: 2
```

## Definicja profilu

Dla klucza leksykalnego:

\[
k=(\operatorname{lemma},\operatorname{UPOS})
\]

silnik buduje cztery rozłączne kanały:

1. `structural`: wejściowa i wyjściowa relacja UD, UPOS drugiego końca, kierunek, odległość oraz droga dwukrokowa;
2. `lexical_roles`: lemat sąsiada zapisany razem z rolą zależnościową;
3. `adjacency`: poprzednie i następne słowo jako baseline;
4. `morphology`: UPOS i wszystkie jawne cechy `FEATS`.

Własny lemat nie jest wpisywany do jego cech. Powtórzony lemat sąsiada zostaje zamaskowany jako `<SELF>`.

## Dokładna miara

Dla dwóch histogramów zliczeń \(a\) i \(b\):

\[
p_a(f)=\frac{a_f}{\sum_g a_g},
\qquad
p_b(f)=\frac{b_f}{\sum_g b_g}.
\]

Podobieństwo jest dokładnym przecięciem histogramów:

\[
S(a,b)=\sum_f\min\bigl(p_a(f),p_b(f)\bigr).
\]

Kod używa `Fraction`, nie `float`. Remisy nie są rozstrzygane kolejnością alfabetu. Raport przechowuje również dokładne pokrycie kluczy i wystąpień zamkniętego słownika oraz przedział rangi:

\[
[r_{\min},r_{\max}]
\]

oraz dolną i górną granicę MRR.

Nie ma minimalnej częstości dobranej po wyniku. Wszystkie przypadki są raportowane w zamrożonych koszykach `1`, `2–4`, `5–9`, `10+`.

## Relacyjny rozkład pierwszoliczbowy tekstu

Cechy zależnościowe z korpusu treningowego są sortowane kanonicznie i otrzymują osobny, wersjonowany kodek pierwszoliczbowy:

\[
N_w=\prod_{f\in\mathcal F}q_f^{c_w(f)}.
\]

W praktyce przechowywany jest rzadki ledger:

```text
[(q1, exponent1), (q2, exponent2), ...]
```

Nie materializuje się gigantycznej liczby, chyba że jawny budżet bitowy na to pozwala.

Namespace tego kodeka brzmi:

```text
UD_DEPENDENCY_FEATURE_CODEBOOK_v0.2
```

Jest celowo oddzielony od:

```text
RNQL_FORMAL_OPERATOR_PRIMES_v0.1
```

Pierwsze w ledgerze cech są odwracalnym adresem serializacji. Nie są ontologią i nie znaczą automatycznie `gradient`, `pamięć` ani `obserwacja`.

## Zamrożony eksperyment

```text
trening             Polish PDB-UD train + dev
in-domain test      Polish PDB-UD test
cross-corpus test   Polish PUD test
wersja               UD 2.18
```

Polish PUD nie jest całkowicie niezależnym holdoutem anotacyjnym. Jego anotacje zostały najpierw przewidziane przez COMBO trenowane na PDB 2.0, następnie ręcznie poprawione i przekonwertowane tą samą procedurą co PDB-UD. Dlatego wynik mierzy transfer między korpusami, nie pełną niezależność genealogii anotacji.

## Uruchomienie

Instalacja lokalna:

```bash
python -m pip install dist/rnql_dependency_induction-0.2.1-py3-none-any.whl
```

Pobranie przypiętych plików UD 2.18:

```bash
rnql-dep fetch --data-dir data/external/ud-2.18
```

Preflight:

```bash
rnql-dep preflight --data-dir data/external/ud-2.18
```

Jeżeli pliki dostarczono ręcznie, należy zamrozić ich bajty przed testem:

```bash
rnql-dep lock --data-dir data/external/ud-2.18
```

`fetch` wykonuje tę operację automatycznie. `run` blokuje analizę, gdy manifestu brakuje albo choć jeden hash się zmienił.

Pełny test:

```bash
rnql-dep run \
  --data-dir data/external/ud-2.18 \
  --output reports/full_ud_2_18_results_v0_2_1.json
```

Porównanie dowolnych dwóch plików CoNLL-U:

```bash
rnql-dep compare \
  --train train.conllu \
  --holdout holdout.conllu \
  --channel structural
```

Inspekcja jednego profilu:

```bash
rnql-dep profile \
  --input train.conllu \
  --lemma różnica \
  --upos NOUN
```

Diagnostyka aliasów formalnych operatorów:

```bash
rnql-dep anchors \
  --train pl_pdb-ud-train.conllu \
  --holdout pl_pud-ud-test.conllu
```

Nawet idealne podobieństwo aliasu ma status `ROUTE`, dopóki słowo nie posiada niezależnego świadka operacyjnego.

## Najważniejsza granica

Ten moduł uczy **profilu użycia słowa**. Nie uczy jeszcze kompletnej semantyki fizycznej słowa.

Aby alias mógł wejść do natywnego języka pytań jako `PASS`, potrzebne są trzy zgodne warstwy:

\[
\boxed{
\text{profil zależnościowy}
+\text{typ formalny}
+\text{świadek domenowy}
}
\]

Wydanie odtwarza także niezmienione zobowiązania domenowe rodzica: dokładną relację częstotliwości wodoru, formułę peptydu GAS z 96 historiami DNA oraz poprawne `ROUTE` dla nieokreślonej struktury białka. Nie są to targety treningowe.

Na przykład `różnica` może być bliska słowom `odróżniać` i `inny`, ale dopiero mapowanie do operatora:

\[
d:C^0\rightarrow C^1
\]

oraz fizyczny świadek różnicy częstotliwości zamykają semantykę `DIFFERENCE`.

## Struktura projektu

```text
src/rnql_dependency_induction/
├── conllu.py          ścisły parser CoNLL-U
├── profiles.py        profile zależnościowe
├── retrieval.py       dokładne rankingi i remisy
├── anchors.py         zamrożone kotwice operatorów
├── grounding.py       bramka profil → typ → świadek domenowy
├── factorization.py   odwracalny prime ledger cech
├── gauge.py           relabeling i kontrole gauge
├── sources.py         registry, fetch, preflight i byte-lock SHA-256
├── experiment.py      zamrożony eksperyment
├── kernel_bridge.py   compiler/decompiler kernela
├── report.py          raport maszynowy
└── cli.py             interfejs `rnql-dep`
```

Pełne wyjaśnienie znajduje się w `docs/` i `spec/DEPENDENCY_INDUCTION_CONTRACT_v0_2.md`.
