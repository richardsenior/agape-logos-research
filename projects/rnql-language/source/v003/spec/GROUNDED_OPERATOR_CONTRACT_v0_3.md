# Kontrakt RNQL Grounded Operator Induction v0.3

## Jednostka awansu

Nie awansuje się lematu. Awansuje się wyłącznie regułę:

\[
(\text{język},\text{lemat},\text{UPOS},\text{rama},\text{typy},\text{kontekst})
\longrightarrow
\text{operator formalny}.
\]

## Cztery tory

- `D` — przeniesienie profilu zależnościowego i porównanie kontrastywne;
- `T` — dokładna unifikacja sygnatur typów;
- `C` — testy parafraz, polisemii i negatywnych ram;
- `W` — niezależny, wykonawczy świadek domenowy.

`PASS` wymaga `D=T=C=W=PASS`. Brak danych językowych daje `ROUTE`, ale nie może zostać zastąpiony ręcznym aliasem. Niezgodność typów lub kontrastu daje `BLOCK`.

## Granica pierwszych

Przypisania `P2`, `P3`, `P5`, `P7`, `P11`, `P13` są dziedziczone bajtowo z RNQL v0.1. Korpus nie może ich zmienić. Pierwsze w codebooku cech UD należą do innego namespace i są wyłącznie odwracalnymi adresami.

## Komunikacja język–świat

Tekst kompiluje się do `RelationalFrame`. Świat rozwija ramę do włókna legalnych eksperymentów. Kontekst może wybrać jedną realizację. Gdy włókno ma więcej niż jeden element, wynik to `ROUTE`; gdy jest puste, `BLOCK`.

Dla ugruntowanego podjęzyka obowiązuje:

\[
\operatorname{Parse}(\operatorname{Render}(Q))=Q.
\]

Dla języka ogólnego parser zwraca włókno hipotez i nie zgaduje jednej semantyki.
