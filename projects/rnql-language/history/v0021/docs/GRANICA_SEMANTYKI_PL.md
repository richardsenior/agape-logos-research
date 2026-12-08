# Granica semantyki: czego korpus może nauczyć

## Bezimienna geometria relacji

Korpus może wykazać, że dwa lematy mają podobne profile:

\[
R(w_1)\approx R(w_2).
\]

Nie wynika z tego jeszcze:

\[
w_1=w_2
\]

ani:

\[
w_1=P_2.
\]

Profile latentne mają gauge. Permutacja nazw osi może zachować wszystkie relacje. Nazwa `gradient` wymaga kotwicy zewnętrznej: sygnatury typu i świadka działania.

## Trzy poziomy znaczenia

```text
poziom 1: użycie językowe
    w jakich rolach i kontekstach występuje słowo

poziom 2: znaczenie formalne
    jaki typowany operator może być jego kanoniczną interpretacją

poziom 3: ugruntowanie domenowe
    jaki eksperyment lub obliczenie certyfikuje operator w świecie
```

`RNQL_DEPENDENCY_INDUCTION_v0.2` realizuje poziom 1 i most diagnostyczny do poziomu 2. Nie zastępuje poziomu 3.

## Przykład `różnica`

Korpus może znaleźć lematy o podobnym użyciu do `różnica`: `odróżniać`, `inny`, `rozróżniać`.

Formalny operator `DIFFERENCE` ma jednak sygnaturę:

\[
d:C^0\to C^1.
\]

Dopiero świadek grafowy lub spektroskopowy pokazuje, że zastosowanie operatora tworzy różnicę na krawędzi. Alias językowy może zostać zatwierdzony, gdy jego pytania kompilują się do tego samego typowanego AST i przechodzą te same falsyfikatory.

## Pierwsze cech a pierwsze operatorów

W wydaniu istnieją dwa ledger’y:

```text
P2 = DIFFERENCE
```

w namespace formalnym oraz na przykład:

```text
q2 = IN:ROOT
```

w lokalnym kodeksie cech UD.

Równość wartości arytmetycznej 2 nie tworzy mostu semantycznego. Każdy token przechowuje `namespace` i `codebook_id`.

## Reguła awansu aliasu

Alias może zostać podniesiony z `candidate` do `accepted` dopiero po spełnieniu wszystkich warunków:

1. stabilny profil w więcej niż jednym korpusie;
2. jednoznaczne typowanie do operatora;
3. brak lepszego konkurencyjnego operatora;
4. świadek wykonawczy w co najmniej jednej domenie;
5. przejście testu paraprazy i negacji;
6. jawny falsyfikator.

v0.2 nie stosuje progu podobieństwa, dlatego automatyczne propozycje pozostają `ROUTE`.
