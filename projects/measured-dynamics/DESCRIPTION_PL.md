# Dynamika na pomiarach — sprawdzian modeli poza symulacją

Projekt przenosi badanie pamięci i reprezentacji dynamiki na publiczne dane pomiarowe Silverbox i Cascaded Tanks. Sprawdza, jak wybór modelu wpływa na przewidywanie odpowiedzi rzeczywistego układu oraz kiedy pozostający błąd uzasadnia dodanie nowej zmiennej opisowej. Syntetyczny model Bouc–Wena służy jako dodatkowa kontrola. Takie zestawienie pozwala porównywać zachowanie metod w warunkach kontrolowanych i w danych, których szczegółów nie ustala autor generatora.

W zbiorze Silverbox dobre rezultaty osiągnął wielomianowy model NARX, wykorzystujący wcześniejsze wartości sygnałów. W Cascaded Tanks pełny wariant wypadł gorzej od wariantu uproszczonego. Oba wyniki pozostają częścią oceny, dzięki czemu zakres skuteczności metody jest widoczny. Osobna procedura bada, czy błąd przewidywania zawiera informację wymagającą dodatkowej osi. W niezmodyfikowanych pomiarach odmówiła jej utworzenia; kontrolowane dodawanie sygnałów pozwalało sprawdzać zdolność wykrywania nowych wymiarów. Audyt ponownie zasymulował 15 zapisanych modeli, bez powtarzania całego procesu ich wyboru i uczenia.

Wartość projektu wynika z zestawienia trafnych prognoz, nieudanego przeniesienia metody i procedury ograniczającej niepotrzebną rozbudowę opisu. Jest to narzędzie do oceny modeli na konkretnych danych, z jawnymi warunkami porównania. Dalsze prace powinny objąć niezależny obiekt pomiarowy, długie przebiegi symulacji oraz koszt obliczeniowy. Szczególnie istotne będzie ustalenie, czy zwiększenie złożoności daje powtarzalną poprawę poza danymi użytymi do wyboru modelu i czy utrzymuje się ona przy zmianie wymuszenia. Do odtworzenia części Silverbox trzeba osobno pobrać oryginalny zbiór danych.

https://www.agapelogos.pl
