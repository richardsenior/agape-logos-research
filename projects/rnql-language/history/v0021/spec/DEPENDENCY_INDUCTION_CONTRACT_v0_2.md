# Kontrakt normatywny RNQL Dependency Induction v0.2

## D1. Niezmienność rodzica

Formalne operatory, ich sygnatury i przypisania pierwszych są dziedziczone bajtowo z `RELATIONAL_NATIVE_QUERY_LANGUAGE_v0.1`. Korpus nie może ich zmienić.

## D2. Rozdzielenie namespace’ów

`RNQL_FORMAL_OPERATOR_PRIMES` oznacza typowane operacje matematyczne. `UD_DEPENDENCY_FEATURE_CODEBOOK` jest wersjonowanym kodekiem cech. Liczby należące do różnych namespace’ów nie mogą być porównywane bez jawnego mostu.

## D3. Jednostka indukcji

Jednostką jest:

\[
k=(\operatorname{lemma},\operatorname{UPOS}).
\]

Forma powierzchniowa nie jest tożsamością profilu.

## D4. Brak bezpośredniego leakage

Lemat celu nie może wystąpić jako cecha własnego profilu. Powtórzony lemat w sąsiednim węźle jest maskowany jako `<SELF>`.

## D5. Oddzielne kanały

Struktura zależności, leksykalne role zależnościowe, sąsiedztwo liniowe i morfologia są raportowane osobno. Nie wolno ukrycie dobierać ich wag.

## D6. Dokładność arytmetyczna

Zliczenia są całkowite. Normalizacje i podobieństwa są ułamkami `Fraction`. Normatywny kod nie używa literałów zmiennoprzecinkowych.

## D7. Remisy

Ranking przechowuje najlepszą i najgorszą możliwą rangę. Kolejność Unicode służy tylko deterministycznej serializacji i nie rozstrzyga remisu naukowego.

## D8. Brak progu częstości

Nie usuwa się rzadkich lematów arbitralnym progiem. Wyniki są stratyfikowane według dokładnie zamrożonych klas liczności.

## D9. Source firewall

Pełny eksperyment może ruszyć wyłącznie po zgodności:

- tagu wydania;
- nazwy pliku;
- liczby zdań;
- liczby słów składniowych;
- lokalnego SHA-256 zapisanego po pobraniu.

Brak danych daje `BLOCK`.

## D10. Holdout

PUD jest holdoutem korpusowym, ale nie jest niezależny od genealogii anotacyjnej PDB. Każdy raport musi zachować to ograniczenie.

## D11. Miara

\[
S(a,b)=\sum_f\min\left(
\frac{a_f}{\sum_g a_g},
\frac{b_f}{\sum_g b_g}
\right).
\]

Nie ma parametru, temperatury, szerokości jądra ani uczonej wagi.

## D12. Kandydaci

Dla zapytania \((w,u)\) kandydatami są klucze obecne w treningu i holdoucie o tym samym UPOS. To jest zamknięty test odzyskania tożsamości profilu, nie klasyfikacja nieznanych słów.

## D13. Anchor firewall

Kotwice słowne mogą orientować profil formalnego operatora. Samo podobieństwo zawsze pozostaje `ROUTE`. `PASS` wymaga operacyjnego świadka poza korpusem.

## D14. Factorization firewall

Kodek cech budowany jest tylko z treningu. Nieznana cecha holdoutu pozostaje w `unresolved`; nie otrzymuje po cichu nowej pierwszej.

## D15. Inwarianty

Wymagane są:

- niezmienniczość na permutację zdań;
- niezmienniczość na globalną zmianę nazw lematów;
- jawna kontrola usunięcia etykiet relacji;
- jawna kontrola usunięcia kierunku;
- zerowy bezpośredni leakage celu.

## D16. Kernel

Różne historie derywacji mogą kompilować się do jednego tokenu profilu. Ich imprinty i włókno dekompilatora muszą pozostać różne.

## D17. Statusy

`PASS` oznacza certyfikowaną zgodność kontraktu lub ukończenie protokołu bez progu. Nie oznacza, że słowo jest tożsame z operatorem matematycznym.

`ROUTE` oznacza nierozstrzygnięcie, remis albo brak świadka operacyjnego.

`BLOCK` oznacza brak źródła, naruszenie typu, leakage, niespójność lub brak wymaganej relacji.


## D18. Pokrycie zamkniętego słownika

Ponieważ test odzyskania ocenia tylko klucze obecne w treningu i holdoucie, każdy wynik musi raportować osobno:

- liczbę wszystkich kluczy holdoutu;
- liczbę kluczy faktycznie ocenionych;
- pokrycie kluczy jako dokładny ułamek;
- liczbę wszystkich wystąpień holdoutu;
- liczbę wystąpień objętych testem;
- pokrycie wystąpień jako dokładny ułamek.

Wysoka trafność przy niskim pokryciu nie może być przedstawiana jako wynik ogólny.

## D19. Niezmienność bajtów podczas biegu

Manifest SHA-256 jest sprawdzany przed analizą i ponownie przed zatwierdzeniem raportu. Zmiana źródła w czasie biegu unieważnia metryki i daje `BLOCK`.

## D20. Promocja aliasu

Profil zależnościowy nie może sam zmienić słownika formalnych operatorów. Promocja aliasu wymaga łącznie: transferu między korpusami, zgodności typu formalnego, testu kontrastywnego oraz operacyjnego świadka domenowego. Nawet ukończony test zależnościowy pozostawia alias w stanie `ROUTE`, dopóki pozostałe zobowiązania nie są zamknięte.

## D21. Dziedziczone świadki domenowe

Wodór, peptyd GAS i granica pytania o białko są kontrolami downstream odziedziczonymi z RNQL v0.1. Nie mogą być używane jako cechy treningowe, targety rankingu ani źródło doboru parametrów induktora.

