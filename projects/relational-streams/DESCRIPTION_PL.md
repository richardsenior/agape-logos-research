# Strumienie relacyjne - od zdarzeń do struktury

Jak odtworzyć strukturę układu, mając do dyspozycji jedynie kolejne obserwacje jego zachowania? Projekt analizuje sesje zdarzeń i próbuje odzyskać graf przejść, określoną geometrię dyskretną oraz stabilne pętle. Bada także transport pojedynczego bitu, czyli sposób, w jaki binarna cecha zmienia się podczas przechodzenia przez układ. Algorytm otrzymuje identyfikatory stanów, granice sesji i wartości bitu, lecz nie dostaje gotowego grafu ani informacji o rodzaju obserwowanej sesji.

Ponowne wykonanie ewaluatora odtworzyło wyniki dla wszystkich 24 zapisanych światów, z identycznym plikiem prognoz. Dodatkowe interwencje na jednym świecie kontrolnym pozwoliły sprawdzić, z czego korzysta metoda. Jednolita zmiana nazw stanów zachowała rezultat. Pomieszanie kolejności zdarzeń zniszczyło stabilną relację, natomiast pomieszanie samych bitów pozostawiło rozpoznaną geometrię, ale usunęło poprawny transport informacji. Rozdzielenie tych efektów pokazuje, że odtworzenie struktury przejść i odtworzenie pamięci drogi są odrębnymi zadaniami.

Wszystkie badane światy pochodzą jednak z jednej rodziny syntetycznego generatora. Ważnym założeniem jest również trwała tożsamość stanów między sesjami: system otrzymuje gotowe, zgodne identyfikatory. Dalsze badania powinny objąć niezależne generatory, ciągłe sygnały bez takich etykiet oraz porównanie z prostymi modelami przejść. Projekt stanowi platformę do sprawdzania, jakie informacje o relacji można odzyskać z historii zdarzeń i jakie dodatkowe dane są do tego potrzebne. Szczególnie istotna jest możliwość oddzielnego testowania wpływu kolejności, nazewnictwa oraz przenoszonej informacji.

https://www.agapelogos.pl
