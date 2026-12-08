# Od tekstu do relacji posiadających własny rozkład

Weźmy zdanie:

```text
to i to
```

W source-locked codebooku:

```text
to → 2
i  → 3
```

Silnik tworzy trzy równoległe kanały.

## Prime inventory

\[
2^2\cdot3.
\]

Przechowuje krotności słów, ale nie kolejność.

## Ordered prime code

```text
[2, 3, 2]
```

Przechowuje kolejność.

## Directed adjacency

```text
2 → 3
3 → 2
```

Przechowuje lokalną gramatykę.

Zdanie:

```text
i to to
```

ma ten sam prime inventory:

\[
2^2\cdot3,
\]

ale inny kod uporządkowany:

```text
[3, 2, 2]
```

i inny graf skierowany.

To jest minimalna odpowiedź na problem przemienności faktoryzacji. Język wymaga jednocześnie:

\[
\boxed{
\text{PrimeLedger}
+
\text{OrderedAST}
+
\text{DirectedRelations}
}
\]

Każdy rekord posiada `codebook_id`, ponieważ zmiana korpusu może zmienić przypisanie słów do pierwszych. Znaczenie formalnych operatorów ma osobny namespace i nie zmienia się wraz z korpusem.
