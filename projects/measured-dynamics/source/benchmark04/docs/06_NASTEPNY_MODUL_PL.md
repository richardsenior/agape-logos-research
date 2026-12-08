# Następna właściwa brama: MRK v0.5

## Proponowana nazwa

**MRK invariant residual certification across environments v0.5**  
**Niezmiennicza certyfikacja residualu między środowiskami**

## Dlaczego właśnie to

v0.4 nie potrzebuje teraz większej biblioteki funkcji. Najpierw trzeba naprawić kryterium, które przyjęło `BRANCH` na zbiornikach mimo braku transferu.

## Rdzeń v0.5

Dla środowisk rozwojowych \(E_1,\dots,E_K\):

\[
G_e(a)=\frac{L_e(M)-L_e(a[M])}{L_e(M)}.
\]

Operacja przechodzi dopiero, gdy:

```text
median gain >= próg
co najmniej 4/5 środowisk ma gain > 0
najgorszy gain nie spada poniżej zamrożonej tolerancji
matched control przegrywa w większości środowisk
aktywacja cech ma wystarczające pokrycie
model pozostaje stabilny free-run
```

Kandydat na wynik skalarowy:

\[
J(a)=\operatorname{median}_eG_e(a)
-\lambda\operatorname{MAD}_eG_e(a)
-\mu\max_e[-G_e(a)]_+.
\]

## Protokół

1. Nie zmieniać jądra v0.1 ani semantyki operacji.
2. Budować środowiska wyłącznie wewnątrz części uczącej: bloki amplitudy, kierunku, pasma i historii.
3. Zamrozić \(K,\lambda,\mu\), progi oraz reguły pokrycia przed kolejnym testem.
4. Sprawdzić retrospektywnie, czy nowy certyfikat odrzuca `BRANCH` na development zbiorników — ten test jest diagnostyczny, nie końcowy.
5. Końcową bramę wykonać na nowym publicznym benchmarku pomiarowym, którego test nie został użyty przy projektowaniu v0.5.

## Kryterium sukcesu

v0.5 jest wartościowe tylko wtedy, gdy jednocześnie:

- zachowuje `REFINE` dla Silverbox;
- zachowuje `CYCLE` dla dodatniej kontroli pamięci;
- nie przyjmuje niestabilnego `BRANCH` w treningowych środowiskach Cascaded Tanks;
- poprawnie przenosi wybrany łańcuch na nowy, nietknięty układ pomiarowy.
