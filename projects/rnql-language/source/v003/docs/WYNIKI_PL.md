# Wyniki v0.3

## Grounding kandydatów

```text
PASS   0
ROUTE  7
BLOCK  5
```

`ROUTE`:

```text
odróżniać::VERB       → DIFFERENCE
pośredniczyć::VERB    → MEDIATION
rozwijać::VERB        → REFINE
uporządkować::VERB    → ORDER
mierzyć::VERB         → OBSERVE
widzieć::VERB         → OBSERVE
zapisywać::VERB       → MEMORY_APPEND
```

Żaden kandydat nie posiada jednocześnie pełnej, kontrastowo dominującej evidencji PDB→PUD.

`BLOCK` dotyczy przede wszystkim pomylenia operatora z jego wynikiem lub własnością:

```text
inny::ADJ             nie jest operatorem różnicy
pośredni::ADJ         nie jest zwrotem relacji
następstwo::NOUN      nie jest operacją porządkowania
wspomnienie::NOUN     nie jest operacją append
ślad::NOUN            nie jest operacją append
```

## Most książki–świat

Sześć kontrolowanych pytań angielskich przechodzi dokładny `parse→render→parse`.

Rama `DIFFERENCE` bez kontekstu rozwija się do dwóch realizacji i daje `ROUTE`. Kontekst wodoru lub grafu wybiera jedną realizację i daje `PASS`. Niezgodny kontekst daje `BLOCK`.

## Kernel

Dwie kolejności sprawdzania `D,T,C,W` dają:

```text
2 historie
1 token
2 imprinty
włókno dekompilatora: 2
```

Porządek audytu nie zmienia sensu decyzji, lecz pozostaje w historii.
