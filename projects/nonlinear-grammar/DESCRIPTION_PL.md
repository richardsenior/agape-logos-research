# Gramatyka nieliniowa - odkrywanie i składanie reguł

Projekt bada, jak z przykładów zmian stanu odtworzyć prostą regułę matematyczną, a następnie włączyć ją do większej biblioteki przekształceń. Punktem wyjścia są niewielkie, rzadkie wielomiany o współczynnikach wymiernych. Reguła zmienia jedną współrzędną na podstawie pozostałych, dzięki czemu można analizować zarówno jej wykonanie, jak i odwrócenie. Rejestr przechowuje pochodzenie reguł oraz sposoby ich składania. Towarzyszący moduł sprawdza, czy lokalne opisy zgadzają się tam, gdzie obejmują te same zdarzenia.

W teście kontrolnym ze współczynnikiem 3/7 system odtworzył właściwy argument, stopień wielomianu i sposób działania reguły. Na 12 punktach niewykorzystanych przy wyborze rozwiązania uzyskał 12 poprawnych przewidywań oraz 12 poprawnych odwróceń. Dodatkowe przykłady pokazały, że złożenie lokalnych widoków wymaga kontroli ich zgodności, nakładania i brakujących informacji. Takie eksperymenty pozwalają badać, kiedy mała kolekcja zasad wystarcza do opisu bogatszej struktury.

Projekt pozostaje prototypem z jawnie opisanym błędem składania funkcji: kontrola podstawień ujawniła sześć niepowodzeń w 18 przypadkach. Ponadto uznanie reguły za nową oznacza jedynie, że nie znaleziono jej wyjaśnienia w dostępnej bibliotece i przy danym budżecie poszukiwań. Kolejne etapy obejmują naprawę składania, testy odporności na szum oraz sprawdzanie lokalnych modeli na nowych obszarach. Wartością naukową jest tu możliwość badania samego procesu budowania języka przekształceń, wraz z jego ograniczeniami.

https://www.agapelogos.pl
