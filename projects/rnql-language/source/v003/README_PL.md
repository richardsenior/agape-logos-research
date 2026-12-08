# RNQL Grounded Operator Induction v0.3

`v0.3` łączy cztery wcześniej rozdzielone warstwy:

\[
\text{profil słowa}
+\text{typ formalny}
+\text{kontrasty znaczeniowe}
+\text{wykonawczy świadek świata}
\longrightarrow
\text{reguła sensu RNQL}.
\]

Najważniejsza korekta brzmi:

> Nie awansujemy słowa jako globalnego aliasu operatora. Awansujemy regułę `słowo + rama argumentów + typy + kontekst → operator`.

Dzięki temu `mierzyć` może oznaczać `OBSERVE` w ramie instrumentu, ale zdanie „pręt mierzy dwa metry” nie zostaje błędnie potraktowane jako pomiar wykonywany przez obserwatora.

## Wynik na danych v0.2.1

Bramka została wykonana retrospektywnie na zamrożonych artefaktach PDB→PUD v0.2.1:

```text
reguły sensu               12
PASS                        0
ROUTE                       7
BLOCK                       5
nowe awansowane aliasy      0
świadki operatorów          6/6 PASS
formalna semantyka pierwszych zmieniona  nie
```

To jest ważny wynik negatywny. Korpus wykazał przenośne profile relacyjne, lecz nie dał jeszcze żadnej nowej reguły sensu spełniającej jednocześnie `D+T+C+W`.

Najbliższe awansu są kontekstowe czasowniki:

```text
rozwijać + token/context     → REFINE          ROUTE
mierzyć + instrument         → OBSERVE         ROUTE
widzieć + sensory port       → OBSERVE         ROUTE
zapisywać + experience       → MEMORY_APPEND   ROUTE
```

Rzeczowniki i przymiotniki, takie jak `wspomnienie`, `ślad`, `następstwo`, `inny` czy `pośredni`, mogą nazywać stan, wynik albo własność, ale nie są automatycznie operacją o sygnaturze formalnej. Otrzymują `BLOCK` tam, gdzie typ się nie zgadza.

## Cztery tory

### D — dependency

Kandydat musi przenieść profil z PDB do PUD i w obu korpusach ściśle pokonać zamrożone kontrasty w kanałach:

```text
structural
lexical_roles
```

Nie ma progu podobieństwa. Brak dominacji oznacza `ROUTE`, nie „prawie PASS”.

### T — type

Sygnatura ramy leksykalnej musi dokładnie zgadzać się z sygnaturą operatora, na przykład:

\[
\texttt{SYSTEM_STATE→READBACK}
\]

dla `OBSERVE`.

### C — contrast

Reguła musi przyjmować poprawne użycie i odrzucać polisemiczny kontrast. Testowane są ramy, nie same napisy.

### W — world witness

Operator musi mieć niezależny, dokładny świadek wykonawczy. W v0.3 są to:

```text
DIFFERENCE      antysymetria różnicy na zorientowanej krawędzi
MEDIATION       zwrot relacji krawędziowej do węzłów z bilansem zero
REFINE          fold(refine(token, context)) = token
ORDER           ten sam inwentarz, różna nieprzemienna historia
OBSERVE         typed observer firewall
MEMORY_APPEND   deterministyczny append-only imprint
```

## Komunikacja modelu książek z modelem świata

Pakiet zawiera działający prototyp wspólnego interfejsu:

```text
tekst książkowy
→ RelationalFrame
→ QueryToken
→ włókno legalnych realizacji świata
→ wybór przez kontekst
→ świadek wykonawczy
→ AnswerToken
→ zdanie naturalne
```

Model wyuczony z książek nie decyduje, co jest prawdą fizyczną. Uczy się, jak ludzie składają relacje, role i pytania. Model świata sprawdza typy, porty, bilanse i świadków.

Dla pytania:

```text
What is the difference between A and B?
```

bez kontekstu istnieją dwie realizacje:

```text
grafowa różnica na krawędzi
różnica częstotliwości wodoru
```

Wynik to `ROUTE`. Po dodaniu:

```text
environment = VACUUM
observer    = COMMON_F1_REGISTER
```

zostaje jedna realizacja wodoru i wynik to `PASS`.

## Odwrotność dekompresji

Proces nie jest zwykłą funkcją odwrotną. Wiele zdań może kompilować się do tej samej ramy, a jedna rama może rozwijać się do wielu eksperymentów:

\[
\text{powierzchnie językowe}
\twoheadrightarrow
\text{rama relacyjna}
\rightsquigarrow
\text{włókno realizacji świata}.
\]

Dlatego „odwrotny proces do dekompresji” ma trzy etapy:

1. **kompresja semantyczna** — tekst do kanonicznej ramy;
2. **ugruntowanie** — rama do włókna legalnych relacji świata;
3. **rozstrzygnięcie kontekstem** — pytanie i środowisko wybierają minimalną realizację.

Dla ugruntowanego podjęzyka obowiązuje dokładny round-trip:

\[
\operatorname{Parse}(\operatorname{Render}(Q))=Q.
\]

Dla języka ogólnego parser musi zwrócić `ROUTE` i zachować włókno hipotez.

## Model z 5000 książek

v0.3 nie zawiera modelu wyuczonego na 5000 książkach. Zawiera wykonawczy kontrakt do jego budowy i mały, jawnie nienaukowy świadek mechanizmu.

Duży model powinien otrzymywać książki po source-locku i kompilować je do zdarzeń `RelationalFrame`, najlepiej z parsera zależnościowego lub semantic-role labelingu. Następnie:

```text
nazwy własne → zmienne typowane
zdania → grafy/hypergrafy ról
parafrazy → wspólne klasy ram
ramy → kandydaci operatorów
operatorzy → bramka D+T+C+W
```

Angielski jest praktycznym pierwszym językiem z powodu bogatszych zasobów narzędziowych i mniejszej fleksji niż polski. Nie jest przez to ontologicznie „prostszy”.

Wejściem programu `books-atlas` jest JSONL zgodny z:

```text
spec/BOOK_RELATIONAL_CORPUS_SCHEMA.json
```

Przykład:

```bash
rnql-ground books-atlas \
  --input relation_frames_5000_books.jsonl \
  --output book_frame_atlas.json
```

Surowe EPUB/PDF wymagają osobnego, wersjonowanego adaptera ekstrakcji i parsera. Nie należy ukrywać go wewnątrz semantyki RNQL.

## Uruchomienie

```bash
python -m pip install \
  dist/rnql_grounded_operator_induction-0.3.0-py3-none-any.whl
```

Pełny raport:

```bash
rnql-ground report --output results.json
```

Jedna reguła:

```bash
rnql-ground gate PL_OBSERVE_MIERZYC_INSTRUMENT
```

Kontrolowane pytanie angielskie:

```bash
rnql-ground ask-en \
  "What is the difference between transition J32 and transition J12?"
```

Ponowne wyprowadzenie toru `D` z pełnego artefaktu v0.2.1:

```bash
rnql-ground derive-evidence \
  --artifacts-zip full_ud_2_18_results_v0_2_1_artifacts.zip \
  --result-json full_ud_2_18_results_v0_2_1.json \
  --output dependency_evidence.json
```

## Najważniejsza granica

\[
\boxed{
\text{książki proponują semantyczne ramy,}
\quad
\text{świat rozstrzyga ich wykonalność}
}
\]

Nie ma gwarancji, że każda relacja opisana w książce odpowiada relacji fizycznej. Książki zawierają również fikcję, metaforę, błędy i sprzeczne perspektywy. Są modelem sposobów mówienia i wyobrażania, nie bezpośrednim sensorem rzeczywistości.
