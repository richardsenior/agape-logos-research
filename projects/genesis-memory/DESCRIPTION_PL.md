# Genesis — jak kolejność działań staje się pamięcią

Genesis bada, jak najprostszy układ może zachować informację o kolejności zdarzeń. Punktem wyjścia są dwie współrzędne binarne oraz dodatkowy bit pamięci. Projekt sprawdza, kiedy wykonanie tych samych działań w różnym porządku prowadzi do odmiennego wyniku i jaki koszt zapisu wiąże się z taką zdolnością. Dzięki niewielkiej liczbie możliwości można przeanalizować całą przyjętą klasę reguł, zamiast opierać wnioski wyłącznie na wybranych przykładach.

Pełna enumeracja objęła 512 reguł. Sześć najtańszych reguł spełniających założone warunki i zachowujących znaczenie kolejności należy do znanej grupy symetrii kwadratu, oznaczanej D4. Druga część projektu bada dwa sprzężone rejestry i ich wspólną pamięć. Kontrolowane odcięcie połączenia, przeniesienie stanu oraz sprawdzenie kierunku oddziaływania pozwalają ustalić, przez jaki element rzeczywiście przechodzi obserwowany efekt. Wynikom towarzyszą obliczenia symboliczne i dokładne kontrole stanów.

Wartość projektu leży w połączeniu wyczerpującej klasyfikacji z eksperymentami, które rozdzielają samo podobieństwo zachowania od wpływu wspólnej pamięci. Wyniki dotyczą jasno określonej architektury: binarnego opisu, centralnego bitu i wybranego sposobu liczenia kosztu. Stanowią podstawę do badania minimalnych mechanizmów pamięci w modelach obliczeniowych. Dalszy rozwój obejmuje większe alfabety stanów, inne koszty zapisu oraz zaburzenia sprzężenia. Pozwoli sprawdzić, które zależności przetrwają zmianę konstrukcji, a które wynikają z jej szczególnych założeń matematycznych i konstrukcyjnych.

https://www.agapelogos.pl
