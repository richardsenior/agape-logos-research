# 6. Granice roszczeń MRK v0.8A

## 6.1. Co wolno twierdzić

1. Zamrożony konstruktor potrafi odzyskać jedną i dwie wstrzyknięte osie na rzeczywistym nośniku Silverbox.
2. Każda przyjęta oś w kontrolach ma osobny witness konieczności na niewidzianym segmencie.
3. Kontrola zerowa nie tworzy globalnego ani kontekstowego piętra.
4. Model poprawnie rozdziela konieczność podprzestrzeni od jednoznaczności jej bazy.
5. W audytowanej reprezentacji nie znaleziono koniecznej osi w surowych danych Silverbox ani Cascaded Tanks.
6. Kandydat Tanks depth-2 jest przykładem lokalnej poprawy, która nie przechodzi swoistości i free-runu.
7. Minimalny rdzeń MRK pozostał bitowo niezmieniony.

## 6.2. Czego nie wolno twierdzić

1. Że rzeczywiste układy nie mają wyższych pięter relacyjnych.
2. Że liczba 12 została wyprowadzona z danych lub praw fizyki.
3. Że cykliczna karta opóźnień jest rzeczywistą topologią urządzenia.
4. Że topology-destroyed control obejmuje wszystkie możliwe alternatywne topologie.
5. Że pozytywna kontrola dowodzi fizycznego istnienia piętra; pokazuje tylko zdolność detektora.
6. Że v0.8A jest niezależnym blind testem lub zewnętrzną prerejestracją.
7. Że brak piętra potwierdza ontologiczną minimalność modelu.
8. Że depth-2 Tanks jest „ukrytym prawdziwym piętrem”.

## 6.3. Właściwe sformułowanie wyniku

> Przy zamrożonym dwunastoelementowym przekroju opóźnieniowym, zamrożonym relacyjnym lifcie v0.7B i zamrożonym protokole osiowej konieczności nie znaleziono w dwóch publicznych zbiorach pomiarowych osi spełniającej równocześnie warunki nowości, niezmienniczości środowiskowej, swoistości, holdout necessity i ciągłego readbacku. Czułość i konserwatywność procedury potwierdziły kontrole na tym samym zmierzonym nośniku.

## 6.4. Status danych

Dane są publiczne i rzeczywiście zmierzone, ale audyt jest retrospektywny. „Measured” odnosi się do nośnika sygnału; część kontroli zawiera syntetycznie wstrzyknięty składnik relacyjny.

## 6.5. Status matematyczny

Twierdzenia o projekcji, randze, kowariancji i niejednoznacznej bazie podprzestrzeni są standardowymi konsekwencjami algebry liniowej i jawnego operatora. Nowość projektu leży w ich złożeniu w protokół narodzin piętra, nie w przypisywaniu sobie klasycznych rezultatów.
