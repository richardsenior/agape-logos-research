# Metodyka indukcji zależnościowej

## 1. Dlaczego zależności, a nie samo sąsiedztwo

W zdaniu słowo może być daleko od swojego argumentu liniowo, lecz pozostawać jego bezpośrednim zależnikiem składniowym. Profile sąsiedztwa mieszają rolę gramatyczną z szykiem i tematem tekstu. Drzewo UD zapisuje jawnie, czy lemat występuje jako podmiot, dopełnienie, predykat, modyfikator, pośrednik lub człon podrzędny.

Nie zakładamy, że UD jest „natywną gramatyką rzeczywistości”. UD jest metodyką obserwatora językowego: typowanym przekrojem, którego zdolność transferową można zmierzyć.

## 2. Profil

Dla każdego wystąpienia tokenu rejestrowane są zdarzenia relacyjne.

Przykład czasownika z podmiotem po lewej i dopełnieniem po prawej:

```text
SELF:UPOS=VERB
IN:ROOT
OUT:nsubj:CHILD_UPOS=NOUN:DIR=L:DIST=1
OUT:obj:CHILD_UPOS=NOUN:DIR=R:DIST=1
```

Profil lematyczny jest sumą zliczeń wszystkich takich zdarzeń.

## 3. Cztery kanały

`structural` nie zawiera tożsamości leksykalnych sąsiadów. Bada rolę składniową.

`lexical_roles` zachowuje słowo sąsiada razem z etykietą krawędzi. Bada semantyczny kontekst relacyjny, ale jest bardziej zależny od tematu.

`adjacency` zachowuje tylko poprzednika i następnika. Jest baseline’em gałęzi v0.1.

`morphology` zachowuje UPOS i wszystkie cechy UD.

## 4. Test odzyskania

Profil klucza \((w,u)\) z holdoutu jest porównywany z profilami treningowymi o tym samym UPOS. Prawidłową etykietą jest ten sam lemat i UPOS.

Tożsamość lematyczna nie występuje w cechach. Służy jedynie do oceny.

## 5. Remisy

Dla prawdziwego kandydata liczymy:

- liczbę kandydatów o wyniku większym;
- liczbę kandydatów o wyniku równym.

Daje to przedział rangi:

\[
r_{\min}=1+n_{>},
\qquad
r_{\max}=n_{>}+n_{=}.
\]

`unique_top1` zachodzi tylko wtedy, gdy oba końce są równe 1.

## 6. Kontrole

Usunięcie etykiet zależności odpowiada pytaniu: czy model używa treści relacji, czy tylko stopnia węzła i UPOS?

Usunięcie kierunku odpowiada pytaniu: czy rozróżnienie „kto zależy od kogo” i lewo/prawo wnosi informację?

Globalne przemianowanie wszystkich lematów sprawdza gauge: wynik nie powinien zależeć od powierzchniowej nazwy osi.

Permutacja zdań sprawdza przemienność akumulacji korpusu. Imprint może zachować kolejność ingestii, lecz token profilu nie powinien się zmienić.

## 7. PUD jako holdout

PUD używa tego samego schematu konwersji co PDB-UD, a początkowa anotacja była przewidywana przez model trenowany na PDB 2.0 i ręcznie korygowana. Test jest więc wartościowy jako zmiana zbioru tekstów, ale nie jako całkowicie niezależny obserwator składniowy.


## 8. Pokrycie

Test jest zamkniętym odzyskaniem tożsamości: ocenia tylko `(lemma, UPOS)` obecne po obu stronach. Dlatego obok MRR i top-1 raportowane jest dokładne pokrycie kluczy i wystąpień. To zapobiega sytuacji, w której wynik wygląda dobrze wyłącznie dlatego, że większość trudnych lub nowych słów wypadła z candidate pool.

## 9. Byte-lock

Liczby zdań i słów nie identyfikują pliku. Po preflighcie każdy plik otrzymuje SHA-256 w `ACQUISITION_MANIFEST.json`. Manifest jest sprawdzany przed biegiem i po obliczeniu metryk. Zmiana nawet niewpływająca na statystyki strukturalne daje `BLOCK`.
