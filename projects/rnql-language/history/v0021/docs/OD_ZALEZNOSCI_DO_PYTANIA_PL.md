# Od profilu zależnościowego do natywnego pytania

## 1. Czego uczy korpus

Dla klucza `(lemat, UPOS)` induktor buduje bezimienny profil ról:

\[
R(w)=\bigl(R_{\rm structural},R_{\rm lexical},R_{\rm adjacency},R_{\rm morphology}\bigr).
\]

Profil może wykazać, że dwa użycia słowa zajmują podobne miejsca w drzewach zależności. Nie wynika z tego jeszcze, że słowo jest tym samym operatorem matematycznym.

## 2. Bramka promocji aliasu

Alias może wejść do RNQL dopiero po przejściu czterech oddzielnych bramek:

\[
\boxed{
\text{transfer zależnościowy}
+\text{typ formalny}
+\text{kontrast językowy}
+\text{świadek domenowy}
}
\]

1. **Transfer zależnościowy** — profil wraca w niewidzianym korpusie.
2. **Typ formalny** — alias pasuje do sygnatury operatora, np. `C0_NODE_STATE -> C1_EDGE_RELATION`.
3. **Kontrast językowy** — parafraza zachowuje program, a negacja albo zamiana ról zmienia go zgodnie z gramatyką.
4. **Świadek domenowy** — operator wykonuje certyfikowaną relację w co najmniej jednej domenie.

Samo podobieństwo profilu zawsze kończy się najwyżej `ROUTE`.

## 3. Wbudowana granica atom → peptyd → białko

v0.2 odtwarza trzy źródłowo zamrożone zobowiązania z RNQL v0.1. Nie są one targetami treningowymi induktora.

### Wodór

Kanoniczne pytanie o różnicę dwóch kanałów ma dokładny odczyt:

\[
730690516650910-730690111486300
=405164610\ \mathrm{Hz}.
\]

Status `PASS` pochodzi z domenowego adaptera i zgodności portów, nie z podobieństwa słów `różnica`, `odjąć` albo `odróżniać`.

### Peptyd GAS

Pytanie o formułę peptydu zwraca:

```text
C8H15N3O5
2 wiązania peptydowe
96 synonimicznych historii DNA
```

To jest świadek operatorów składania, kolejności i zachowania lineage.

### Białko

Pytanie o „strukturę hemoglobiny” bez środowiska, obserwatora i zespołu konformerów pozostaje `ROUTE`. Poprawna składnia pytania nie wystarcza do jednoznacznej odpowiedzi fizycznej.

## 4. Jak będzie działało pytanie po indukcji

Docelowy przepływ:

```text
zdanie polskie
→ parser zależnościowy
→ kanoniczny AST RNQL
→ rozwiązanie aliasów przez profile
→ type-checking
→ adapter domenowy
→ PASS / ROUTE / BLOCK
```

Induktor nie powinien zastępować parsera ani runtime'u. Dostarcza resolverowi uporządkowane kandydatury aliasów wraz z proweniencją, pokryciem i remisem.

## 5. Aktualny status

Pełny transfer PDB→PUD nie został wykonany bez bajtów źródłowych, dlatego promocja aliasów jest obecnie zablokowana. Mechaniczny świadek potwierdza jedynie, że profile zależnościowe potrafią zachować rolę po zmianie powierzchniowych sąsiadów.
