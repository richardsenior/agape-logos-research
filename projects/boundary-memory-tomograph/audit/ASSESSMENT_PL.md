# Ocena naukowa: tomograf 29I/29J

## Co jest obiecujące

Wersje 29I i 29J rozróżniają obserwację odpowiedzi brzegowej od interwencji zaciskającej kanał. Z widm wielu opóźnień i aktywnych zapytań próbują odtworzyć pary oraz grupy ukrytej hierarchii 8→4→2. Pliki w źródłowym katalogu `private/` są syntetyczną prawdą eksperymentu, nie prywatnymi danymi osobowymi; zachowano je, aby powtórzyć ocenę.

29J trafia 31 z 31 klas i 27 z 27 par oraz makrogrup w pierwotnym zestawie. Wcześniejszy audyt potwierdził klasy także bez szumu i dla nowych ziaren generatora. Dla większego szumu skuteczność klasyfikacji spada: 29 z31 przy 1% i 11 z31 przy 2%. To wyniki jednej zadanej rodziny, nie ogólna identyfikowalność każdej struktury.

## Krytyczna wada

Po samej permutacji etykiet portów `[3,0,6,1,7,4,2,5]`, z prawidłowym przepisaniem prawdy, klasyfikacja spada do 10 z31. Pary i makrogrupy nadal są poprawne27 z 27. Źródłem jest wrażliwość reprezentacji globalnych trybów na konwencję znaków/orientacji. Model nie powinien zmieniać twierdzenia o strukturze tylko dlatego, że te same porty otrzymały inne numery.

Bieżący `run_checks.py` odtwarza pierwotny przypadek i kontrprzykład bez szumu. Status passed oznacza pomyślne odtworzenie obu wyników, w tym ujawnionej porażki. Nie oznacza, że błąd niezmienniczości naprawiono. Zachowany kod naukowy jest identyczny z oryginałem; reproducer jest osobnym audytem.

## Dalsza praca

Warto zachować tomograf jako laboratorium identyfikowalności, głównie jego parowanie i grupowanie. Następny etap powinien użyć podprzestrzeni niezmienniczych albo orientacji wyznaczonej z danych, a następnie niezależnego generatora i mocnego aktywnego baseline. Konieczne jest oddzielne rozliczenie identyfikacji lokalnych par i klasy globalnej.

Świeży kontrprzykład: `reproduce_port_permutation.py` i `../verification/tomograph/`. Historyczny szerszy audyt: `historical_tomograph_audit.json` oraz `HISTORICAL_AUDIT_PL.md`.
