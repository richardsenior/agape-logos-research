# Pipeline relacyjny dla 5000 książek

## Warstwa źródłowa

Każda książka potrzebuje:

```text
book_id
licence
source hash
edition/language
tokenizer version
parser version
```

Nie wolno mieszać wydań ani cicho poprawiać tekstu po source-locku.

## Warstwa językowa

1. segmentacja zdań;
2. tokenizacja i lematyzacja;
3. dependency parse lub semantic-role labeling;
4. zamiana nazw własnych na zmienne typowane;
5. wycinanie lokalnych ram predykat–argument;
6. zachowanie kolejności, negacji, modalności, źródła i czasu narracji.

## Relacyjny atlas

Każda rama staje się hiper-krawędzią:

\[
R(role_1:x_1,\ldots,role_k:x_k).
\]

Parafrazy mogą zostać zgrupowane tylko wtedy, gdy ich mapy ról i kontrasty są zgodne. Wynikiem nie jest embedding, lecz wersjonowany atlas:

```text
frame id
role signature
surface aliases
book/document support
counterexamples
unresolved variants
```

## Most do świata

Rama książkowa trafia do `D+T+C+W`.

- `D`: czy relacja jest trwała między książkami, autorami i gatunkami;
- `T`: czy role pasują do operatora świata;
- `C`: czy metafory i polisemiczne użycia są odseparowane;
- `W`: czy istnieje wykonawczy świadek.

## Holdouty

Właściwe rozcięcia:

```text
leave-author-out
leave-book-out
leave-genre-out
leave-century-out
leave-domain-out
```

Dla nauki do białka szczególnie ważny jest `leave-domain-out`: operator wyprowadzony z języka ogólnego musi przejść bez zmiany sygnatury do fizyki, chemii i biologii.

## Pierwsza wersja praktyczna

Nie zaczynać od 5000 PDF-ów. Zacząć od około 50–100 książek public-domain w jednym, source-locked formacie oraz jednego parsera. Dopiero po przejściu round-tripów, nulli i holdoutów zwiększać korpus.

v0.3 dostarcza polecenie:

```bash
rnql-ground books-atlas --input frames.jsonl --output atlas.json
```

Zakłada ono, że zewnętrzny adapter przygotował już `RelationalFrame`. Jest to świadome rozdzielenie ekstrakcji tekstu od semantyki świata.
