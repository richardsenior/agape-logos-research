# Hysteretic Law Decoder — przewidywanie układów z pamięcią

Hysteretic Law Decoder bada układy, których odpowiedź zależy od aktualnego wejścia oraz przebytej drogi. Przy tej samej wartości wymuszenia mogą one zachowywać się inaczej, ponieważ zachowują ślad wcześniejszych zmian. Celem projektu jest wykorzystanie tej historii do prognozowania dalszego przebiegu. Model rozdziela dyskretną trasę zmian, ciągły stan oraz wyuczone wagi. Poszczególne składniki można niezależnie wyłączać, aby sprawdzić ich rzeczywisty udział w trafności przewidywań.

Badania objęły pięć syntetycznych światów, z osobnym uczeniem dla każdego z nich i łącznie 60 prognozami. Powtórny audyt odtworzył wyniki oraz poprawił porównanie z wariantem pozbawionym historii. Po tej korekcie pełny model nadal uzyskiwał lepszy wynik w 52 przypadkach, choć jego przewaga była mniejsza niż w pierwotnym porównaniu. Eksperymenty pokazują użyteczność pamięci w tej klasie zadań i pozwalają oddzielić wpływ całego modelu od wkładu poszczególnych mechanizmów.

Prognozy zakładają znajomość przyszłego wymuszenia: model przewiduje odpowiedź układu na zadane działanie. Obecne wyniki dotyczą danych sztucznych oraz obiektów, na których model wcześniej się uczył. Projekt jest prototypem identyfikacji dynamiki, z możliwym kierunkiem zastosowań w analizie sygnałów i sterowaniu. Następny etap to test według wcześniej ustalonej procedury na nowym obiekcie pomiarowym oraz nowych wymuszeniach. Porównanie z silnymi metodami odniesienia przy jednakowym budżecie danych pozwoli określić, kiedy dodatkowa reprezentacja historii przynosi praktyczną korzyść.

https://www.agapelogos.pl
