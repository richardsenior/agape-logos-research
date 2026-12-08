# Komunikacja modelu książek z modelem świata

## Dwa modele, inne obowiązki

Model książkowy \(L\) uczy się relacji występujących w wypowiedziach:

\[
L:\text{tekst}\to\text{ramy, role, parafrazy, narracje}.
\]

Model świata \(W\) przechowuje typowane systemy, porty i runtime:

\[
W:\text{QueryToken}\to\text{AnswerToken / ROUTE / BLOCK}.
\]

Wspólnym językiem jest `RelationalFrame`, nie słowo ani embedding.

## Proponowany interfejs

\[
\mathcal L
\xrightarrow{\operatorname{compress}}
\mathcal R
\xrightarrow{\operatorname{ground}}
\mathcal P(\mathcal W).
\]

`compress` ilorazuje parafrazy. `ground` jest wielowartościowe i zwraca włókno realizacji świata.

Kontekst wybiera podwłókno:

\[
\mathcal F(R\mid\Gamma)
=
\{w\in W:w\models R\land\Gamma\}.
\]

- \(|\mathcal F|=1\) → `PASS`;
- \(|\mathcal F|>1\) → `ROUTE`;
- \(|\mathcal F|=0\) → `BLOCK`.

## Równowaga różnych rzutów

Nie wymagamy, aby tekst, równanie i doświadczenie były identyczne. Wymagamy, aby diagramy readbacku komutowały:

\[
\operatorname{Read}_j(g_{ij}(x_i))
=
\operatorname{Translate}_{ij}(\operatorname{Read}_i(x_i)).
\]

Niezgodność nie jest kasowana. Trafia do debt ledgeru jako:

```text
translation debt
missing context
observer mismatch
world contradiction
```

## Książki nie są sensorem prawdy

Korpus obejmujący 5000 książek zawierałby:

- obserwacje;
- teorie;
- metafory;
- fikcję;
- błędy;
- historycznie sprzeczne ontologie.

Dlatego model książkowy może proponować ramy i priory hipotez. Tylko kontakt z typowanym modelem świata może nadać im status wykonawczy.

## Naturalne pytanie

Naturalność pochodzi z modelu książkowego. Jednoznaczność pochodzi z `RelationalIR` i world gate.

```text
natural sentence
→ fiber of frames
→ type/context restriction
→ world experiment fiber
→ answer
→ controlled natural rendering
```

Ta architektura pozwala korzystać z dużego modelu językowego bez oddawania mu prawa do ukrytej zmiany fizycznej semantyki.
