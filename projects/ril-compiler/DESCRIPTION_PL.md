# MRK-RIL - język relacji i kompilator adapterów

MRK-RIL bada, czy różne modele można opisywać wspólnym językiem działań, zachowując jasno określone znaczenie wykonywanych operacji. Projekt obejmuje składnię, interpreter oraz kompilator adapterów, które łączą ten język z konkretnymi układami. Podstawowe działania dotyczą kierowania przepływem, zapisywania zmian i przechodzenia między reprezentacjami. Typowanie pozwala sprawdzić, czy dana operacja pasuje do wybranego obiektu i jego dostępnych połączeń. Dzięki temu podobieństwo dwóch opisów można analizować poprzez ich wykonanie i obserwowalne skutki.

W teście kontrolnym pięciostanowego automatu poprawnie wykonano wszystkie 63 badane sekwencje działań. Kontrole sprawdzały również błędne porty, ukryte przemianowanie stanów, uszkodzenie połączeń i zachowanie odczytu po zmianie reprezentacji. Wynik pokazuje, że wspólny interpreter potrafi obsłużyć przygotowany przykład i ujawnić określone naruszenia jego struktury. Obecny test równoważności wymaga jednak identycznej liczby stanów, przez co odrzuca także niektóre automaty dające ten sam obserwowalny wynik.

Naukowa wartość projektu polega na precyzyjnym badaniu przenośności reguł między modelami. Dotychczasowe próby transferu do EEG, białek i modelu wody nie wykazały przewagi nad przyjętym prostym punktem odniesienia. Dlatego dalsze prace koncentrują się na rozdzieleniu wspólnego języka od wspólnego mechanizmu, porównywaniu uproszczonych reprezentacji automatów oraz sprawdzeniu nowego adaptera na niezależnych danych. Pakiet stanowi wykonywalne laboratorium takich porównań, z zachowanymi wynikami dodatnimi i ujemnymi.

https://www.agapelogos.pl
