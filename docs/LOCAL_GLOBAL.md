# Lokalnie / globalnie — co udało się zachować jako naukę

W archiwum istnieje wykonany rdzeń tej intuicji. Najmocniejsza wersja zdania brzmi:

> Lokalna obserwacja jest ograniczeniem określonego stanu globalnego. Z lokalnych obserwacji można odtworzyć stan globalny, jeżeli obserwacje są zgodne, pokrywają potrzebne informacje i rozróżniają dopuszczalne stany. Reguła składania musi uwzględniać nakładania oraz relacje.

To jest treściwsze niż samo „globalne jest sumą lokalnych”, ponieważ wskazuje warunki, które można sprawdzić i obalić eksperymentem.

## 1. Przekrój wymaga jawnej mapy obserwacji

Zapis `x_i = P_i W` oddziela globalny stan W, lokalny wynik x_i i regułę obserwacji P_i. Słowo „przekrój” może oznaczać różne operacje: ograniczenie funkcji do fragmentu dziedziny, projekcję wektora, marginalizację rozkładu, pomiar operatora lub efektywną odpowiedź po eliminacji wnętrza. Tych operacji nie wolno utożsamiać bez definicji.

Sam pojedynczy przekrój zwykle nie wyznacza W. Dla liniowych map warunek jednoznaczności to

\[
\bigcap_i \ker P_i = \{0\}.
\]

Oznacza to, że żaden niezerowy tryb globalny nie pozostaje niewidoczny dla wszystkich obserwatorów. Osobno potrzebny jest warunek istnienia: zebrane obserwacje muszą należeć do obrazu złożonej mapy P. Sprzeczne obserwacje mogą nie opisywać żadnego wspólnego W.

Jeżeli P ma pełny rząd kolumnowy, a obserwacje są zgodne, rekonstrukcja ma postać

\[
W=(P^\mathsf{T}P)^{-1}P^\mathsf{T}x.
\]

W szumie ta formuła rozwiązuje zadanie najmniejszych kwadratów; dokładna odwracalność nie zapewnia jeszcze stabilności. Potrzebna jest kontrola uwarunkowania mapy obserwacji.

## 2. Sklejenie wymaga zgodności

Dla pokrycia U_i przez lokalne dziedziny sekcje s_i muszą dawać ten sam wynik na wspólnych fragmentach U_i ∩ U_j. W atlasie z różnymi współrzędnymi trzeba dodatkowo respektować reguły przejścia i ich zgodność przy przejściu przez trzy nakładające się obszary.

Istnienie i jednoznaczność sklejenia są własnością konkretnej klasy obiektów; nie wynikają z samego użycia słowa „lokalne”. W formalizmie snopa są właśnie częścią warunku definiującego dopuszczalne sklejenie. W skończonym eksperymencie trzeba sprawdzić te warunki dla zadeklarowanej dziedziny, a nie wnioskować od kilku zgodnych punktów o całym kontinuum.

## 3. Suma wymaga korekty nakładania lub dodatkowych warstw

Dwa przekroje (x,y) i (y,z) zawierają y dwukrotnie. Zwykła suma po włożeniu do wspólnej przestrzeni daje (x,2y,z). Rekonstrukcja musi skorygować krotność pokrycia. W innych modelach potrzebne są wagi, podział jedności lub operacja ilorazowa identyfikująca wspólne fragmenty.

Gdy globalny obiekt ma interakcje, potrzebne są także składniki relacyjne. W `global-cell-gluing` liczności globalne są produktami; ich rozwinięcie zawiera wyrazy par i trójek. W `boundary-memory-tomograph` efektywna pamięć zawiera sprzężone wnętrze. Oba przykłady pokazują, że właściwe złożenie zależy od struktury modelu.

Zdanie „globalny stan może być lokalnym przekrojem jeszcze większego” jest spójne, jeśli istnieje kolejna jawna mapa W = QV. Nie wyznacza samo przez się V ani nie dowodzi istnienia jednej nieskończonej hierarchii.

## 4. Wybrane, wykonane projekty

| Projekt | Wykonana konstrukcja i wynik | Granica wniosku |
|---|---|---|
| [nonlinear-grammar](../projects/nonlinear-grammar/README.md), odziedziczony test v0.25K | Trzy lokalne dekodery na 20 zdarzeniach; dwa nakładania po dwa zdarzenia; korespondencja, zgodność i odwrotny powrót. Świeży audyt: 13/13 kontroli oraz 4/4 ilustracji ograniczeń. | Skończony, celowo skonstruowany przykład w wąskiej gramatyce. Nakładania mają specjalną geometrię; punkty walidacyjne uczestniczą w wyborze. |
| [global-cell-gluing](../projects/global-cell-gluing/README.md) v0.22 | Bezpośrednie zliczenia trzech krzywych; globalne warstwy tensorowe; kontrola dualności bez dodatniości. Świeżo 21/21 kryteriów. Dodatkowa prognoza wyłącznie z czterech punktów daje błędy [0,0,0] dla trzech dalszych stopni. | Globalny produkt jest zadany w generatorze. Znane tożsamości algebraiczne; brak dowodu klasycznej RH. |
| [boundary-memory-tomograph](../projects/boundary-memory-tomograph/README.md) v0.29I/J | Rodzina efektywnych odpowiedzi brzegowych i pamięci wnętrza, pakowana oddzielnie. | Ocenę wyników i znanego błędu orientacji podaje README tej rodziny. Nie wolno automatycznie przenosić certyfikatu dodatniej przestrzeni zredukowanej na cały ukryty układ. |

Źródła dowodowe w repozytorium: `projects/nonlinear-grammar/LOCAL_GLOBAL_PL.md`, `projects/nonlinear-grammar/results/audit_local_global.json`, `projects/global-cell-gluing/results/verification.json`, `projects/global-cell-gluing/results/original_gate.json` oraz niezmienione źródła obu projektów. Nowy kod kontroli i zakres zmian są opisane jawnie.

## 5. Starszy trop: obiekt globalny i lokalne przekroje białka

Źródła projektowe [GLOBAL_RELATION_OBJECT_V2](https://drive.google.com/file/d/1K6uk_YnokFJUfWESDlkV0X575YHXtXC7/view) i [GLOBAL_SECTION_LIFT_V1](https://drive.google.com/file/d/1ZZKfWJLCx2a75W3kcy9DOkYd--KJC3PX/view) pokazują wcześniejszą wersję pomysłu: wspólny relacyjny nośnik i lokalne dekodery fragmentów białka. To istotny ślad historii projektu, lecz dostępne wyniki nie uzasadniają promowania go do zweryfikowanej metody przewidywania struktury.

W pierwszym raporcie niewielka poprawa poprawności granic występuje przy wariancie używającym rzeczywistej fazy; nie występuje dla odpowiednika rekonstruowanego z wysyłanego opisu. W drugim raportowana zgodność z nośnikiem źródłowym około 0,003697 Å wymaga zachowania lokalnych reszt i sposobu osadzenia. To wynik odtwarzania wcześniej istniejącego nośnika, a nie taki sam błąd względem nieznanej prawdziwej struktury. Badanie obejmuje pięć fragmentów/łańcuchów. Deklaracja kompresji „11 → 4” nie liczy pełnego kosztu zachowanych reszt.

W rozpoznanych źródłach nie uzyskano kompletnego minimalnego kodu pozwalającego niezależnie odtworzyć te wyniki. Zachowujemy więc ten trop w opisie historii i prac do rozwinięcia; nie dokładamy niepełnego pakietu jako mocnej perełki. Do publicznego repozytorium nie trafiają prywatne rozmowy.

## 6. Najbardziej rozstrzygający następny eksperyment

Warto zbudować wspólny benchmark rekonstrukcji z lokalnych widoków z trzema oddzielnymi testami: istnienie, jednoznaczność i stabilność. Generator powinien mieć warianty z celową luką pokrycia, sprzecznym nakładaniem, niewidocznym globalnym trybem, szumem oraz nową geometrią nakładań. Dobór gramatyki i korespondencji powinien kończyć się przed użyciem końcowego zbioru testowego. Dobra metoda ma poprawnie odtwarzać możliwe przypadki i jawnie odmawiać w niemożliwych — obie odpowiedzi są wartościowym wynikiem badawczym.
