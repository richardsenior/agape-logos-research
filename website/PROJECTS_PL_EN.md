# Agape Logos - opisy projektów / Project descriptions

https://www.agapelogos.pl

Wydanie / Release: 2026-12-08

## 01. Genesis — jak kolejność działań staje się pamięcią

### PL

Genesis bada, jak najprostszy układ może zachować informację o kolejności zdarzeń. Punktem wyjścia są dwie współrzędne binarne oraz dodatkowy bit pamięci. Projekt sprawdza, kiedy wykonanie tych samych działań w różnym porządku prowadzi do odmiennego wyniku i jaki koszt zapisu wiąże się z taką zdolnością. Dzięki niewielkiej liczbie możliwości można przeanalizować całą przyjętą klasę reguł, zamiast opierać wnioski wyłącznie na wybranych przykładach.

Pełna enumeracja objęła 512 reguł. Sześć najtańszych reguł spełniających założone warunki i zachowujących znaczenie kolejności należy do znanej grupy symetrii kwadratu, oznaczanej D4. Druga część projektu bada dwa sprzężone rejestry i ich wspólną pamięć. Kontrolowane odcięcie połączenia, przeniesienie stanu oraz sprawdzenie kierunku oddziaływania pozwalają ustalić, przez jaki element rzeczywiście przechodzi obserwowany efekt. Wynikom towarzyszą obliczenia symboliczne i dokładne kontrole stanów.

Wartość projektu leży w połączeniu wyczerpującej klasyfikacji z eksperymentami, które rozdzielają samo podobieństwo zachowania od wpływu wspólnej pamięci. Wyniki dotyczą jasno określonej architektury: binarnego opisu, centralnego bitu i wybranego sposobu liczenia kosztu. Stanowią podstawę do badania minimalnych mechanizmów pamięci w modelach obliczeniowych. Dalszy rozwój obejmuje większe alfabety stanów, inne koszty zapisu oraz zaburzenia sprzężenia. Pozwoli sprawdzić, które zależności przetrwają zmianę konstrukcji, a które wynikają z jej szczególnych założeń matematycznych i konstrukcyjnych.

### EN - Genesis - how the order of actions becomes memory

Genesis investigates how a minimal system can retain information about the order of events. It begins with two binary coordinates and an additional memory bit. The project asks when applying the same actions in a different order changes the outcome, and how much memory writing this ability requires. Because the model is small, the entire specified class of rules can be examined rather than a few selected examples.

The exhaustive search covers 512 rules. Six rules achieve the lowest writing cost while satisfying the imposed conditions and preserving order dependence. They belong to D4, the known symmetry group of a square. A second experiment studies two coupled registers with shared memory. Cutting their connection, transplanting a state and checking the direction of influence reveal which intermediate component carries the effect. Symbolic calculations and exact checks of 625 states support these results.

The project offers a transparent framework for studying minimal computational memory. Its conclusions are conditional on binary states, central memory, the coupling scheme and a particular cost measure. They do not establish a physical origin of particles. Future work will test larger state alphabets, alternative writing costs and independently selected coupling perturbations to distinguish robust relationships from consequences of the chosen construction.

## 02. FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć

### PL

FLOW–RETURN–LIFT bada związki między przepływem, powrotem do wcześniejszego stanu i rozbudową pamięci potrzebnej do przewidywania. W centrum projektu znajduje się pytanie, jak znane stałe i funkcje matematyczne pojawiają się w prostych procesach obliczeniowych. Poszczególne konstrukcje prowadzą do liczby e, liczby π, złotej proporcji oraz sinusa i cosinusa, bez wpisywania rozwinięć dziesiętnych tych wartości do generatora. Ich źródłem są określone reguły składania zmian, obrotu i rekurencji.

W przeprowadzonych kontrolach odtworzono zbieżność tych konstrukcji oraz sprawdzono ich zależność od rozdzielczości i przyjętego zegara. Eksperymenty pokazują, jak dokładność wyniku zmienia się wraz ze sposobem wykonywania kolejnych kroków. Osobno zbadano, które części mechanizmu rzeczywiście wpływają na wynik. Kontrola odłączenia jednego kanału pokazała, że jego obecność nie jest konieczna dla części rezultatów. Pomaga to precyzyjnie ustalić, co wynika z przepływu, a co zostało wcześniej zapisane w architekturze.

Projekt rozwija także rozróżnienie między pamięcią przechowywaną, aktywnie wykorzystywaną i potrzebną do prognozowania. Wyniki są konstrukcjami warunkowymi: zależą od wybranej algebry, metryki, normalizacji czasu i reguł rozbudowy modelu. Ich znaczenie polega na pokazaniu tych zależności w uruchamialnym kodzie i poddaniu ich kontrolom. Kolejnym etapem jest jeden wspólny mechanizm, w którym zachowana historia wpływa na dalszy przepływ, oraz sprawdzenie odporności uzyskiwanych zależności na zmianę sposobu opisu.

### EN - FLOW-RETURN-LIFT - mathematical constants, return and memory

FLOW-RETURN-LIFT explores relationships between flow, return to an earlier state and the memory needed for prediction. It asks how familiar mathematical constants and functions arise in simple computational processes. Separate constructions approach e, pi, the golden ratio, sine and cosine without inserting their decimal expansions into the generators. The results follow from specified rules for composing increments, rotating states and updating recurrent memory.

Reproduction checks examine convergence, numerical resolution and clock normalization. They also test which components actually influence the outputs. Replacing the scalar FLOW readout leaves RETURN and LIFT unchanged in one implementation. This intervention helps identify which relationships are causal within the code and which follow from an architecture chosen beforehand. Changing the clock alters the measured return time, making the role of normalization explicit.

The project also distinguishes stored memory, active memory and memory required for prediction. Its scientific value lies in executable constructions and tests that expose their assumptions. The conclusions depend on the algebra, metric, clock and permitted update rules; they do not establish that memory and order alone uniquely determine every constant. The next step is a single frozen mechanism in which retained history affects subsequent flow, followed by interventions on order, timing and representation to test the robustness of its behavior.

## 03. Hysteretic Law Decoder — przewidywanie układów z pamięcią

### PL

Hysteretic Law Decoder bada układy, których odpowiedź zależy od aktualnego wejścia oraz przebytej drogi. Przy tej samej wartości wymuszenia mogą one zachowywać się inaczej, ponieważ zachowują ślad wcześniejszych zmian. Celem projektu jest wykorzystanie tej historii do prognozowania dalszego przebiegu. Model rozdziela dyskretną trasę zmian, ciągły stan oraz wyuczone wagi. Poszczególne składniki można niezależnie wyłączać, aby sprawdzić ich rzeczywisty udział w trafności przewidywań.

Badania objęły pięć syntetycznych światów, z osobnym uczeniem dla każdego z nich i łącznie 60 prognozami. Powtórny audyt odtworzył wyniki oraz poprawił porównanie z wariantem pozbawionym historii. Po tej korekcie pełny model nadal uzyskiwał lepszy wynik w 52 przypadkach, choć jego przewaga była mniejsza niż w pierwotnym porównaniu. Eksperymenty pokazują użyteczność pamięci w tej klasie zadań i pozwalają oddzielić wpływ całego modelu od wkładu poszczególnych mechanizmów.

Prognozy zakładają znajomość przyszłego wymuszenia: model przewiduje odpowiedź układu na zadane działanie. Obecne wyniki dotyczą danych sztucznych oraz obiektów, na których model wcześniej się uczył. Projekt jest prototypem identyfikacji dynamiki, z możliwym kierunkiem zastosowań w analizie sygnałów i sterowaniu. Następny etap to test według wcześniej ustalonej procedury na nowym obiekcie pomiarowym oraz nowych wymuszeniach. Porównanie z silnymi metodami odniesienia przy jednakowym budżecie danych pozwoli określić, kiedy dodatkowa reprezentacja historii przynosi praktyczną korzyść.

### EN - Hysteretic Law Decoder - predicting systems with memory

Hysteretic Law Decoder studies systems whose response depends on both the current input and the path taken to reach it. The same forcing value can produce different outputs because earlier changes leave a memory. The project uses that history to predict subsequent behavior. Its model separates a discrete trajectory, a continuous state and learned weights. Components can be disabled independently to measure their contribution to prediction quality.

Experiments cover five synthetic worlds, trained separately, with 60 forecasts in total. Reproduction checks also repair a comparison model that originally omitted an intercept. After this correction, the full model still performs better in 52 cases, although the advantage is much smaller than the original comparison suggested. These controls distinguish the benefit of the complete representation from the effect of individual mechanisms.

Forecasts assume that future forcing is known: the task is to predict the response to a specified input. Current evidence concerns artificial data and worlds on which the model has already been trained. The project is a prototype for identifying dynamics, with possible applications in signal analysis and control. Its next step is a frozen evaluation on a new measured system and new forcing patterns. Strong reference methods with the same data and tuning budgets are needed to determine when the additional memory representation provides a practical advantage.

## 04. Dynamika na pomiarach — sprawdzian modeli poza symulacją

### PL

Projekt przenosi badanie pamięci i reprezentacji dynamiki na publiczne dane pomiarowe Silverbox i Cascaded Tanks. Sprawdza, jak wybór modelu wpływa na przewidywanie odpowiedzi rzeczywistego układu oraz kiedy pozostający błąd uzasadnia dodanie nowej zmiennej opisowej. Syntetyczny model Bouc–Wena służy jako dodatkowa kontrola. Takie zestawienie pozwala porównywać zachowanie metod w warunkach kontrolowanych i w danych, których szczegółów nie ustala autor generatora.

W zbiorze Silverbox dobre rezultaty osiągnął wielomianowy model NARX, wykorzystujący wcześniejsze wartości sygnałów. W Cascaded Tanks pełny wariant wypadł gorzej od wariantu uproszczonego. Oba wyniki pozostają częścią oceny, dzięki czemu zakres skuteczności metody jest widoczny. Osobna procedura bada, czy błąd przewidywania zawiera informację wymagającą dodatkowej osi. W niezmodyfikowanych pomiarach odmówiła jej utworzenia; kontrolowane dodawanie sygnałów pozwalało sprawdzać zdolność wykrywania nowych wymiarów. Audyt ponownie zasymulował 15 zapisanych modeli, bez powtarzania całego procesu ich wyboru i uczenia.

Wartość projektu wynika z zestawienia trafnych prognoz, nieudanego przeniesienia metody i procedury ograniczającej niepotrzebną rozbudowę opisu. Jest to narzędzie do oceny modeli na konkretnych danych, z jawnymi warunkami porównania. Dalsze prace powinny objąć niezależny obiekt pomiarowy, długie przebiegi symulacji oraz koszt obliczeniowy. Szczególnie istotne będzie ustalenie, czy zwiększenie złożoności daje powtarzalną poprawę poza danymi użytymi do wyboru modelu i czy utrzymuje się ona przy zmianie wymuszenia. Do odtworzenia części Silverbox trzeba osobno pobrać oryginalny zbiór danych.

### EN - Measured Dynamics - evaluating models on experimental data

Measured Dynamics brings the study of memory and dynamical representations to public Silverbox and Cascaded Tanks measurements. It examines how model selection affects predictions of a real system and when the remaining error justifies an additional descriptive variable. A synthetic Bouc-Wen model provides a controlled comparison. Together, these datasets expose methods to both constructed examples and observations whose details are not defined by the project generator.

For Silverbox, a polynomial NARX model using earlier signal values achieves good results. For Cascaded Tanks, the full variant performs worse than a simpler ablation. Both outcomes remain part of the assessment. A separate procedure tests whether residual error supports an additional axis. It declines to introduce one in the unmodified measurements, while injected signals serve as positive controls. Reproduction checks simulate 15 saved models without repeating the complete selection and training process.

The project's value is methodological: it combines successful predictions, unsuccessful transfer and a mechanism for limiting unnecessary model growth. Its claims concern particular datasets and explicit evaluation conditions. Future work should include an independently measured system, long simulation horizons and computational cost. A decisive question is whether greater complexity delivers repeatable improvements beyond the data used to choose the model, and whether those improvements survive changes in forcing and initialization. Reproducing Silverbox requires obtaining its original dataset separately.

## 05. Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru

### PL

Dimension Birth Atlas bada, ile niezależnych rytmów naprawdę kryje się w obserwowanym sygnale. Wiele widocznych częstotliwości może pochodzić z jednego procesu: być jego harmonicznymi, czyli wielokrotnościami podstawowego rytmu. Projekt szuka sposobu odróżnienia takiej sytuacji od obecności dodatkowej, niezależnej fazy. Nazwa „narodziny wymiaru” oznacza tutaj rozszerzenie opisu potrzebnego do wyjaśnienia danych. Jest to pytanie o budowę modelu, istotne wszędzie tam, gdzie z jednego przebiegu trzeba odtworzyć ukryte składowe.

Metoda analizuje to, czego dotychczasowy opis nie potrafi wyjaśnić, sprawdza zgodność lokalnych reprezentacji oraz ocenia wynik na odłożonej części sygnału. Uwzględnia też zależności między częstotliwościami. W ponownie wykonanych eksperymentach syntetycznych poprawnie zachowała jeden wymiar dla wspólnych harmonicznych i rozpoznała dwa wymiary dla pary niezależnych rytmów quasiokresowych. Pakiet zawiera również kontrole matematyczne i testy programu. W sytuacjach niejednoznacznych algorytm może pozostawić wynik nierozstrzygnięty.

Wartością projektu jest jawne kryterium, kiedy dodawać modelowi nową składową, a kiedy wystarcza lepszy opis istniejącej. Dotychczasowe wyniki dotyczą ograniczonej rodziny sztucznie generowanych sygnałów. Cztery niezależne fazy zmieszane w jednym kanale pozostają trudnym przypadkiem. Kolejnym etapem są sygnały rzeczywiste, bliskie częstotliwości, szum oraz porównania ze standardowymi metodami analizy przy jednakowej długości obserwacji. Takie sprawdzenie pozwoli ocenić przydatność podejścia w praktycznych zadaniach rozpoznawania dynamiki.

### EN - Dimension Birth Atlas - when a signal needs another dimension

Dimension Birth Atlas asks how many independent rhythms are present in an observed signal. Several visible frequencies may originate from a single process as harmonics of its fundamental rhythm. The project seeks to distinguish that situation from an additional, independent phase. Here, the birth of a dimension means expanding the model needed to describe the data. It addresses a practical question: how can hidden components be inferred from a limited observation?

The method examines unexplained residuals, checks consistency between local representations and evaluates predictions on a reserved part of the signal. It also accounts for harmonic relationships. In repeated synthetic experiments, it retains one dimension for shared harmonics and identifies two dimensions for a quasiperiodic pair. The package includes mathematical controls and software tests. Ambiguous cases can remain unresolved instead of forcing a confident answer.

Its potential contribution is an explicit decision procedure for adding a component or improving the description of an existing one. Current evidence covers a limited family of generated signals. Four independent phases mixed into one channel remain unresolved. The next stage requires real observations, closely spaced frequencies, noise and comparisons with standard analysis methods under the same observation budget. Those tests will establish whether the approach offers a useful advantage in practical dynamical identification.

## 06. Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw

### PL

Atomic Multiview bada, czy ten sam obiekt można rozpoznać w różnych zestawach jego własności. Materiałem eksperymentalnym są dane dotyczące 93 pierwiastków, przedstawione poprzez odmienne opisy fizykochemiczne. Model otrzymuje anonimowe rekordy i próbuje ustalić, które z nich odnoszą się do tego samego pierwiastka. Pozwala to sprawdzić ideę tożsamości zachowanej pomimo zmiany sposobu opisu. Praktyczne pytanie brzmi: jak łączyć informacje z różnych źródeł, kiedy ich wspólna etykieta została usunięta?

Algorytm uczy się przekształceń między reprezentacjami i ocenia zgodność przejścia w obu kierunkach. Następnie dopasowuje rekordy jeden do jednego. W odtworzonym eksperymencie na końcowej próbie 20 pierwiastków uzyskano odpowiednio 65%, 70% i 55% poprawnych przypisań dla trzech par opisów. W dwóch przypadkach uwzględnienie wzajemności poprawiło wynik względem samego przejścia jednokierunkowego. Oddzielono dane służące rozwojowi, doborowi ustawień i końcowemu sprawdzianowi, co umożliwia kontrolę sposobu oceny.

Konfiguracja elektronowa oraz znane własności pierwiastków stanowią dane wejściowe. Wynik dotyczy więc jakości rozpoznawania i łączenia reprezentacji. Obiecującym kierunkiem zastosowania jest integracja zbiorów opisujących te same obiekty za pomocą różnych pomiarów. Obecna próba końcowa jest mała, a część opisów współdzieli cechy. Dalsza ocena powinna obejmować kolejne podziały danych, brakujące pomiary, szum oraz porównanie z dobrze dostrojonymi metodami referencyjnymi. Dopiero wtedy będzie można oszacować zakres przewagi tego podejścia.

### EN - Atomic Multiview - recognizing the same element across representations

Atomic Multiview investigates whether the same object can be recognized through different sets of properties. Its experimental material comprises records for 93 chemical elements, organized into distinct physicochemical representations. Given anonymous records, the model attempts to match entries that refer to the same element. This tests identity across descriptions and addresses a practical integration problem: how can datasets be connected after their shared labels have been removed?

The algorithm learns transformations between representations and evaluates agreement in both directions. It then assigns records one to one. In the reproduced experiment, a final holdout of 20 elements yields matching accuracies of 65%, 70% and 55% for three pairs of views. Reciprocal matching improves two results compared with a directional cost alone. Development, validation and final test records are separated, allowing the evaluation procedure to be inspected.

Electronic configurations and known elemental properties are supplied as inputs. The result therefore concerns recognition and representation matching, rather than deriving atomic structure. A possible application is integrating datasets that describe the same objects through different measurements. Current evidence is limited by the small final holdout and features shared between some views. Repeated splits, missing data, noise and equally tuned reference methods are needed before the size and scope of any practical advantage can be established.

## 07. Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami

### PL

Molecular Shape Transfer sprawdza, czy kształt krzywej energii oddziaływania można przenieść między parami cząsteczek po odpowiednim przeskalowaniu. Punktem odniesienia jest para cząsteczek wody. Jej krzywa zostaje znormalizowana, a następnie wykorzystana do odtworzenia przebiegu energii w innych układach. Projekt bada w ten sposób zakres wspólnej struktury różnych oddziaływań. Jest to prosty, przejrzysty eksperyment: niewielka liczba założeń pozwala dokładnie zobaczyć zarówno działanie metody, jak i przyczyny jej ograniczeń.

Model korzysta z podanej energii minimum oraz odpowiadającej mu odległości badanego układu. Na tej podstawie przewiduje pozostały kształt krzywej. Porównanie wykonano z referencyjnymi obliczeniami chemii kwantowej S66x8. Dla pięciu wybranych układów z wiązaniem wodorowym średni względny błąd bezwzględny wyniósł około 1,9%. W całej próbie 12 nowych układów wzrósł do około 14,2%, a niektóre przypadki oddziaływań dyspersyjnych dały znacznie większe odchylenia. Wyniki wskazują więc na wyraźną zależność jakości transferu od rodziny oddziaływania.

Projekt może służyć jako niewielki wzorzec porównawczy dla metod przenoszenia informacji między podobnymi układami molekularnymi. Jego zakres obejmuje przewidywanie kształtu przy znanych punktach odniesienia, co pozwala oddzielić to zadanie od obliczania całej energii od podstaw. Następnym krokiem jest badanie pełnego zestawu referencyjnego, sprawdzanie nowych rodzin cząsteczek oraz ocena pochodnych energii, związanych z siłami. Szczególnie istotne będzie porównanie metod korzystających z dokładnie takiej samej informacji wejściowej.

### EN - Molecular Shape Transfer - transferring interaction curves between molecules

Molecular Shape Transfer tests whether an interaction energy curve can be transferred between molecular pairs after rescaling. A water dimer supplies the reference shape. Its normalized curve is used to predict energies in other systems, exploring how much structure different interactions share. The algorithm is small and transparent, making both its successful behavior and its limitations directly inspectable.

The model receives the target system's equilibrium energy and corresponding distance. It then predicts the remaining curve shape from those anchors. Evaluation uses S66x8 reference calculations from quantum chemistry. For five selected systems with hydrogen bonds, mean relative absolute error is approximately 1.9%. Across all 12 new or stress systems, the mean increases to approximately 14.2%, with substantially larger errors for some dispersion interactions. These results show that transfer quality depends strongly on the interaction family.

The project can serve as a compact benchmark for transferring information between related molecular systems. Its task is shape prediction with supplied anchors, so it does not calculate the complete energy surface from first principles. Further work should cover the full reference collection, hold out entire molecular families and evaluate energy derivatives associated with forces. Comparisons must receive the same input information. The key question is how much predictive value remains once target anchors and family selection are accounted for.

## 08. Tomograf pamięci — odkrywanie ukrytej struktury

### PL

Tomograf pamięci bada, ile można dowiedzieć się o wnętrzu układu, obserwując jego odpowiedzi na zewnętrzne pobudzenia. Punktem wyjścia jest sytuacja, w której dostępne są wejścia i wyjścia, natomiast połączenia wewnętrzne pozostają ukryte. Projekt analizuje odpowiedzi pojawiające się z różnym opóźnieniem oraz wyniki kontrolowanego blokowania wybranych kanałów. Na tej podstawie próbuje rozpoznać, które elementy tworzą pary i większe grupy. Rozdziela przy tym zwykłą obserwację od interwencji, która zmienia warunki działania badanego układu.

W zaprojektowanej rodzinie eksperymentów poprawnie odtworzono wszystkie 27 sprawdzanych par i grup, także po zmianie nazw portów. Jednocześnie kontrola ujawniła słabość globalnego klasyfikatora: po zmianie numeracji tych samych portów skuteczność spadła z 31/31 do 10/31. Projekt zachowuje ten kontrprzykład: ujawnia on zależność globalnego klasyfikatora od numeracji portów, przy zachowanej poprawności parowania i grupowania.

Wartość badawcza polega na sprawdzaniu granic poznawania układu z jego zachowania. Zestaw pozwala porównywać skuteczność różnych pytań eksperymentalnych i oceniać, kiedy dostępne obserwacje wystarczają do rekonstrukcji. Obecne wyniki dotyczą syntetycznej, z góry określonej hierarchii. Dalsze prace obejmują odporność na szum, nowe struktury i usunięcie zależności od oznaczeń. Tak rozwijana metoda może stać się punktem wyjścia do identyfikacji układów dynamicznych oraz analizy sieci o częściowo niedostępnym wnętrzu.

### EN - Memory Tomograph - reconstructing hidden structure from boundary responses

Memory Tomograph investigates what can be learned about a system's interior from responses to external stimulation. Inputs and outputs are accessible while internal connections remain hidden. The project studies responses across multiple delays and controlled clamping of selected channels. It uses this information to identify pairs and larger groups, distinguishing passive observation from interventions that change how the system operates.

Within the specified synthetic hierarchy, all 27 evaluated pairings and macrogroupings are recovered, including after port labels are permuted. A separate control reveals a serious weakness in the global classifier: correct classifications fall from 31 out of 31 to 10 out of 31 after relabeling the same ports. Pairing and grouping remain correct. The package retains this counterexample so that local reconstruction and global interpretation can be assessed separately.

The research value lies in testing the limits of identifying hidden structure from behavior. The setup supports comparisons between experimental queries and clarifies when observations contain enough information for reconstruction. Current results concern a constructed hierarchy of eight channels grouped into four pairs and two larger groups. Further work must remove dependence on label and orientation conventions, then test noise, independently generated structures and stronger comparison methods. The resulting evidence will determine whether the approach can support practical identification of partially observed dynamical networks.

## 09. QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej

### PL

QED One-Loop jest demonstratorem numerycznym jednopętlowej poprawki do oddziaływania elektronu z fotonem. Projekt wykorzystuje standardową elektrodynamikę kwantową i algebrę Diraca, aby sprawdzić, czy wynik obliczeń pozostaje zgodny z wymaganymi relacjami matematycznymi. Jego celem jest zbudowanie przejrzystego punktu odniesienia dla dalszych eksperymentów z reprezentacją informacji. Szczególne znaczenie ma pytanie, które własności wyniku zachowują się przy zmianie opisu, a które zależą od pominięcia części danych.

W odtworzonej kontroli całkę obliczono na 38 016 punktach. Sprawdzono zgodność z tożsamością Warda, poprzeczność oraz możliwość rekonstrukcji wyniku w bazie ośmiu tensorów. Otrzymane małe błędy zgodności wskazują na spójność implementacji w zastosowanych warunkach obliczeniowych. Osobny test pokazał, jak odrzucenie jednego rodzaju informacji zmniejsza rozpoznawaną rangę z ośmiu do siedmiu. Przywrócenie tego kanału odzyskuje pełną rangę. Pozwala to badać utratę informacji wynikającą z samego sposobu obserwacji znanej struktury.

Zachowano także negatywny wynik eksperymentu łączącego warstwy modelu z zerami funkcji zeta: ich kanoniczna kolejność nie uzyskała przewagi nad porównywanymi przypisaniami. Dzięki temu pakiet dokumentuje zarówno poprawnie odtwarzane obliczenia, jak i ograniczenie dodatkowej hipotezy. Status projektu to benchmark obliczeniowy oparty na zadanej teorii fizycznej. Dalsze prace powinny obejmować niezależną implementację, wyniki analityczne oraz systematyczne badanie zbieżności i wpływu regulatorów. Taka podstawa pozwala oceniać kolejne pomysły przy zachowaniu kontroli nad dokładnością i znaczeniem uzyskanych rezultatów.

### EN - QED One-Loop - auditing numerical quantum electrodynamics

QED One-Loop is a numerical demonstrator of the one-loop correction to the interaction between an electron and a photon. It uses standard quantum electrodynamics and Dirac algebra to examine whether the calculation respects the required mathematical relations. The aim is to establish a transparent reference for experiments with information representation. A central question concerns which properties survive a change of description and which change when part of the information is discarded.

The reproduced calculation evaluates the integral at 38,016 quadrature points. Checks cover the Ward identity, transversality, and reconstruction in a basis of eight tensors. Small residuals support the internal consistency of this implementation under its chosen numerical and regulator settings. A separate experiment shows how removing one information channel reduces the observed rank from eight to seven. Restoring that channel recovers the full rank.

The package also retains a negative result for a proposed connection between model layers and zeta zeros: their canonical ordering did not outperform the compared assignments. Its scientific value lies in reproducible calculations and explicit limits on interpretation. The project is a computational benchmark within an assumed physical theory. Further work should compare an independent implementation and analytical results, and examine convergence and regulator dependence before advancing new physical claims.

## 10. MRK-RIL - język relacji i kompilator adapterów

### PL

MRK-RIL bada, czy różne modele można opisywać wspólnym językiem działań, zachowując jasno określone znaczenie wykonywanych operacji. Projekt obejmuje składnię, interpreter oraz kompilator adapterów, które łączą ten język z konkretnymi układami. Podstawowe działania dotyczą kierowania przepływem, zapisywania zmian i przechodzenia między reprezentacjami. Typowanie pozwala sprawdzić, czy dana operacja pasuje do wybranego obiektu i jego dostępnych połączeń. Dzięki temu podobieństwo dwóch opisów można analizować poprzez ich wykonanie i obserwowalne skutki.

W teście kontrolnym pięciostanowego automatu poprawnie wykonano wszystkie 63 badane sekwencje działań. Kontrole sprawdzały również błędne porty, ukryte przemianowanie stanów, uszkodzenie połączeń i zachowanie odczytu po zmianie reprezentacji. Wynik pokazuje, że wspólny interpreter potrafi obsłużyć przygotowany przykład i ujawnić określone naruszenia jego struktury. Obecny test równoważności wymaga jednak identycznej liczby stanów, przez co odrzuca także niektóre automaty dające ten sam obserwowalny wynik.

Naukowa wartość projektu polega na precyzyjnym badaniu przenośności reguł między modelami. Dotychczasowe próby transferu do EEG, białek i modelu wody nie wykazały przewagi nad przyjętym prostym punktem odniesienia. Dlatego dalsze prace koncentrują się na rozdzieleniu wspólnego języka od wspólnego mechanizmu, porównywaniu uproszczonych reprezentacji automatów oraz sprawdzeniu nowego adaptera na niezależnych danych. Pakiet stanowi wykonywalne laboratorium takich porównań, z zachowanymi wynikami dodatnimi i ujemnymi.

### EN - MRK-RIL - a relational language and adapter compiler

MRK-RIL investigates whether different models can share a language of actions while retaining a precise meaning for each operation. The project includes a syntax, interpreter, and adapter compiler that connect this language to specific systems. Its basic actions concern routing, recording changes, and switching representations. Types check whether an operation fits the selected object and its available connections. Similarity between descriptions can therefore be examined through execution and observable consequences.

In a controlled five-state automaton, all 63 tested action sequences were executed correctly. Further checks cover incorrect ports, hidden state renaming, damaged transitions, calibration isolation, and preserved observations after a representation change. These results establish functionality for the tested finite system. The current equivalence checker, however, requires the same number of states and a bijection. It therefore rejects some machines that have identical observable behaviour.

The project's research value lies in making portability claims operational and testable. Historical attempts to transfer a mechanism to EEG, proteins, and a water model did not demonstrate gains over the chosen persistence baseline. Further work should compare minimized automata and evaluate an independent adapter with predefined observables and stronger reference methods. The package provides an executable environment for distinguishing a common descriptive language from an empirically shared mechanism, with both successful checks and failed transfers retained.

## 11. Gramatyka nieliniowa - odkrywanie i składanie reguł

### PL

Projekt bada, jak z przykładów zmian stanu odtworzyć prostą regułę matematyczną, a następnie włączyć ją do większej biblioteki przekształceń. Punktem wyjścia są niewielkie, rzadkie wielomiany o współczynnikach wymiernych. Reguła zmienia jedną współrzędną na podstawie pozostałych, dzięki czemu można analizować zarówno jej wykonanie, jak i odwrócenie. Rejestr przechowuje pochodzenie reguł oraz sposoby ich składania. Towarzyszący moduł sprawdza, czy lokalne opisy zgadzają się tam, gdzie obejmują te same zdarzenia.

W teście kontrolnym ze współczynnikiem 3/7 system odtworzył właściwy argument, stopień wielomianu i sposób działania reguły. Na 12 punktach niewykorzystanych przy wyborze rozwiązania uzyskał 12 poprawnych przewidywań oraz 12 poprawnych odwróceń. Dodatkowe przykłady pokazały, że złożenie lokalnych widoków wymaga kontroli ich zgodności, nakładania i brakujących informacji. Takie eksperymenty pozwalają badać, kiedy mała kolekcja zasad wystarcza do opisu bogatszej struktury.

Projekt pozostaje prototypem z jawnie opisanym błędem składania funkcji: kontrola podstawień ujawniła sześć niepowodzeń w 18 przypadkach. Ponadto uznanie reguły za nową oznacza jedynie, że nie znaleziono jej wyjaśnienia w dostępnej bibliotece i przy danym budżecie poszukiwań. Kolejne etapy obejmują naprawę składania, testy odporności na szum oraz sprawdzanie lokalnych modeli na nowych obszarach. Wartością naukową jest tu możliwość badania samego procesu budowania języka przekształceń, wraz z jego ograniczeniami.

### EN - Nonlinear grammar - inducing and composing transformation rules

This project studies how examples of state changes can identify a simple mathematical rule and how that rule can enter a larger library of transformations. Its starting point is a restricted class of small, sparse polynomials with rational coefficients. A rule changes one coordinate using other coordinates, which allows both execution and inversion to be checked. A registry records each rule's origin and composition history. A companion module tests whether local descriptions agree on shared events.

In a controlled example with coefficient 3/7, the system recovered the relevant argument, polynomial degree, and transformation. It predicted all 12 held-out points correctly and inverted all 12 results. These points were excluded from candidate selection. Additional local-to-global checks illustrate why combining local views requires compatible overlaps and information about what each view omits.

The implementation remains a research prototype with a documented composition bug: six of 18 substitution cases fail. A rule classified as new is only unexplained within the available library and search budget; this is not a proof of absolute irreducibility. The next steps are to repair composition, separate selection from evaluation throughout the pipeline, and test noisy observations and unfamiliar overlapping regions. Its scientific potential is the explicit study of how a usable transformation language grows while keeping its limitations inspectable.

## 12. Strumienie relacyjne - od zdarzeń do struktury

### PL

Jak odtworzyć strukturę układu, mając do dyspozycji jedynie kolejne obserwacje jego zachowania? Projekt analizuje sesje zdarzeń i próbuje odzyskać graf przejść, określoną geometrię dyskretną oraz stabilne pętle. Bada także transport pojedynczego bitu, czyli sposób, w jaki binarna cecha zmienia się podczas przechodzenia przez układ. Algorytm otrzymuje identyfikatory stanów, granice sesji i wartości bitu, lecz nie dostaje gotowego grafu ani informacji o rodzaju obserwowanej sesji.

Ponowne wykonanie ewaluatora odtworzyło wyniki dla wszystkich 24 zapisanych światów, z identycznym plikiem prognoz. Dodatkowe interwencje na jednym świecie kontrolnym pozwoliły sprawdzić, z czego korzysta metoda. Jednolita zmiana nazw stanów zachowała rezultat. Pomieszanie kolejności zdarzeń zniszczyło stabilną relację, natomiast pomieszanie samych bitów pozostawiło rozpoznaną geometrię, ale usunęło poprawny transport informacji. Rozdzielenie tych efektów pokazuje, że odtworzenie struktury przejść i odtworzenie pamięci drogi są odrębnymi zadaniami.

Wszystkie badane światy pochodzą jednak z jednej rodziny syntetycznego generatora. Ważnym założeniem jest również trwała tożsamość stanów między sesjami: system otrzymuje gotowe, zgodne identyfikatory. Dalsze badania powinny objąć niezależne generatory, ciągłe sygnały bez takich etykiet oraz porównanie z prostymi modelami przejść. Projekt stanowi platformę do sprawdzania, jakie informacje o relacji można odzyskać z historii zdarzeń i jakie dodatkowe dane są do tego potrzebne. Szczególnie istotna jest możliwość oddzielnego testowania wpływu kolejności, nazewnictwa oraz przenoszonej informacji.

### EN - Relational streams - recovering structure from events

How much of a system's structure can be recovered from sequences of observations? This project analyses sessions of events to reconstruct a transition graph, a specified discrete geometry, and stable loops. It also examines the transport of a single bit: how a binary attribute changes while the system is traversed. The algorithm receives state identifiers, session boundaries, and paired bit values, but no explicit graph or labels identifying session types.

Re-running the evaluator reproduces the predictions for all 24 archived synthetic worlds byte for byte. Interventions in one controlled world help identify what the method uses. A consistent renaming of states preserves the result. Shuffling event order destroys the stable relation. Shuffling only the bits preserves the recovered geometry but removes reliable bit transport. These controls distinguish the recovery of transitions from the recovery of information carried along a path.

All tested worlds nevertheless come from one designed generator family. Persistent state identity across sessions is another important input: the system is given mutually consistent identifiers. Further evaluation should use independent generators, continuous observations without ready-made labels, and strong transition-model baselines. The research value is a testable account of which relational properties depend on order, naming, and paired information. It does not yet establish equivalent reconstruction from unrestricted real-world signals.

## 13. RNQL - język pytań i kontrola znaczenia

### PL

RNQL bada przejście od zdania do jawnie określonej operacji: co dane pytanie oznacza, jakiego kontekstu wymaga i kiedy można je poprawnie wykonać. Projekt łączy parser ograniczonego podjęzyka polskiego, opis gramatyki, typowanie operatorów i analizę profili użycia słów. Celem jest język, którego interpretację można prześledzić krok po kroku. Każda proponowana reguła znaczenia musi przejść kontrolę zgodności z zadaniem i dostępnym świadectwem wykonania, zanim zostanie uznana za obowiązującą.

W aktualnej kontroli oceniono 12 kandydatów na nowe reguły lub aliasy. Żaden nie spełnił wszystkich warunków zatwierdzenia nowego znaczenia. Jednocześnie kontrolowany przykład potwierdził możliwość przejścia od zdania do reprezentacji, ponownego odtworzenia zdania i wykonania jawnie zdefiniowanej operacji. Publiczna demonstracja polska korzysta z sześciu syntetycznych zdań. Wyniki pokazują działanie określonego języka oraz jego mechanizmu kwalifikowania hipotez, przy zachowaniu widocznej granicy między przygotowaną interpretacją a nowo rozpoznanym znaczeniem.

Badania profili gramatycznych korzystają z wcześniej oznaczonych ról składniowych i zamkniętego słownika. Kodowanie cech za pomocą liczb pierwszych służy ich odwracalnemu adresowaniu. Naukowy potencjał projektu dotyczy przejrzystego łączenia gramatyki, kontekstu i działania. Następnym krokiem jest jedna dobrze określona rodzina czynności, obejmująca wieloznaczność, nowe zdania i porównanie z mocną metodą leksykalną. RNQL może w ten sposób stać się narzędziem badania, kiedy uzasadnione jest wykonanie polecenia, a kiedy potrzebne jest doprecyzowanie.

### EN - RNQL - typed questions and accountable interpretation

RNQL studies how a sentence can become an explicitly defined operation: what a question means, which context it requires, and when it can be executed. The project combines a parser for a restricted Polish sublanguage, a grammar specification, typed operators, and profiles of word usage. Its aim is an interpretation process that can be inspected step by step. A proposed meaning rule must satisfy checks against the task and available execution evidence before it is promoted.

The current gate evaluates 12 candidate rules or aliases. None satisfies every condition for promotion: seven receive ROUTE and five receive BLOCK. A controlled English example nevertheless passes parsing, rendering, parsing again, and execution of its explicit operator witness. The public Polish demonstration uses six synthetic sentences. These results establish functionality within the designed language while making the boundary between predefined interpretation and newly supported meaning visible.

The grammatical-profile experiments use annotated syntactic roles and a closed vocabulary. Prime-number encoding provides reversible feature addresses; it does not derive natural meaning from the primes. The research potential concerns transparent links between grammar, context, and action. The next step is a well-defined task family with ambiguity, previously unseen sentences, and a strong lexical baseline, measuring both correct execution and appropriate requests for clarification.

## 14. RNQL Developmental - uczenie działania w kontekście

### PL

RNQL Developmental bada, jak rozpoznawać działania na podstawie śladów ruchu i zmian stanu. Szczególne znaczenie ma kontekst: podobnie wyglądająca relacja może prowadzić do innych skutków zależnie od miejsca rozpoczęcia lub wcześniejszych działań. Projekt obejmuje dwie gałęzie eksperymentów: rozpoznawanie gestów w syntetycznym świecie o 625 stanach oraz budowanie częściowego atlasu, w którym nie zawsze istnieje jeden wspólny punkt odniesienia. Pozwala to pytać, kiedy potrzebna jest dodatkowa informacja o stanie.

Pełne powtórzenie zapisanego eksperymentu wersji 0.9 odtworzyło cały obiekt wynikowy: 71 przejść, 142 stany końcowe i sześć przypadków braku wspólnego centrum. To potwierdzenie odtwarzalności konkretnego świata i protokołu. Metoda pracuje jednak w ustalonej rodzinie konstrukcji: dopuszczalne pierwotne okresy ograniczono do 3, 4 i 5, a schemat rozdzielania relacji jest z góry określony. Wyniki dotyczą więc rozpoznawania struktury w przygotowanej klasie modeli.

Wartość projektu polega na sprawdzaniu, czy uwzględnienie kontekstu zmienia przewidywanie skutków działania i pozwala poprawnie rozdzielić pozornie identyczne przypadki. Transfer do rzeczywistych danych pomiarowych pozostaje otwarty. Przygotowany zapis dźwiękowy pochodzi z modelu; potwierdzenie metody na niezależnych pomiarach wymaga osobnego eksperymentu. Kolejne badania powinny wprowadzić generator o innych okresach i geometrii, porównanie z klasycznym modelem stanowym oraz testy nowych przyszłych przebiegów. Dzięki temu można ocenić, czy dodatkowa struktura służy przewidywaniu, czy przede wszystkim odtwarza założenia konstrukcji.

### EN - RNQL Developmental - learning actions in context

RNQL Developmental studies how actions can be identified from movement traces and state changes. Context is central: an apparently similar relation may produce different consequences depending on the starting point or preceding actions. The project contains two experimental branches. One recognises gestures in a synthetic world with 625 states; the other constructs a partial atlas in which a common reference point need not exist. Both examine when an additional description of state becomes necessary.

Re-running the complete frozen version 0.9 experiment reproduces its entire result object, including 71 transitions, 142 endpoint states, and six cases without a common centre. This establishes reproducibility for that world and protocol. The construction nevertheless assumes a restricted model family: primitive periods are drawn from 3, 4, and 5, and the relation-splitting scheme is predefined.

The scientific question is whether adding context improves prediction of action outcomes and separates cases that otherwise appear identical. Transfer to measured data remains unverified. The accompanying sound recording is generated from the model, not an independent physiological measurement. Further work should introduce different periods and geometry, compare classical state models, and test unseen future trajectories. Such experiments would distinguish useful predictive memory from a representation that mainly recovers the assumptions built into its generator.

## 15. Liczby pierwsze bliźniacze - struktura, przerwy i pamięć

### PL

Projekt bada strukturę liczb pierwszych przez układ par otaczających wielokrotności sześciu. Dla liczb 6k−1 i 6k+1 zapisuje dwa bity wskazujące ich pierwszość. W tym obrazie para bliźniacza otrzymuje kod 11, a obie liczby złożone kod 00; para 3 i 5 stanowi osobny wyjątek. Pierwszość wyznacza sito, natomiast reprezentacja pozwala analizować kolejność, sąsiedztwo i odległości między zdarzeniami. Metafora „DNA liczb” odnosi się tutaj do zapisu struktury i historii kolejnych przekształceń tego kodu.

Weryfikacja objęła milion komórek oraz wielowarstwową selekcję, porównaną z dwudziestoma przestawieniami kolejności. Pokazała, że wzrost udziału par bliźniaczych w głębszych warstwach w dużej mierze wynika z samej reguły wyboru. To pozwala postawić precyzyjniejsze pytanie: jaka informacja o pierwszych pozostaje ponad efekt sita, lokalnej gęstości i selekcji? Zachowanie długości przerw i granic badanego zakresu umożliwia odwrócenie operacji usuwania pustych komórek, która bez tej pamięci traciłaby część informacji.

Projekt łączy eksperymenty na ciągach z kontrolami matematycznych modeli bram. Analogia między bliźniaczymi pierwszymi a bramą półprzewodnika pozostaje hipotezą wymagającą określenia mierzalnej odpowiedzi fizycznej. Obecna wartość leży w odtwarzalnych testach, jawnych kontrprzykładach i sposobie rozliczania informacji traconej podczas kompresji. Kolejny etap to sprawdzenie z góry ustalonych miar na nowych zakresach liczb oraz porównanie ich z odpowiednio dobranymi modelami kontrolnymi.

### EN - Twin primes - structure, gaps, and memory

This project studies prime-number structure through pairs surrounding multiples of six. For 6k−1 and 6k+1, it records two bits indicating primality. A twin-prime pair receives code 11, while two composite endpoints receive code 00; the pair 3 and 5 is a separate exception. Primality is supplied by a sieve. The representation then supports analysis of order, neighbourhoods, and distances between events. The “number DNA” metaphor refers to this recorded structure and the history of transformations applied to it.

Verification covers one million cells and a multilayer selection rule compared with 20 order shuffles. The rising proportion of twin pairs in deeper layers is largely explained by selection itself. This motivates a sharper question: which information remains beyond sieving constraints, local density, and the selection procedure? Retaining gap lengths and range boundaries makes deletion of empty cells reversible.

Sequence experiments are accompanied by checks of mathematical gate models and explicit counterexamples. The suggested analogy with a semiconductor gate remains a hypothesis requiring a defined physical observable and a measured response. Current value lies in reproducible hypothesis testing and accounting for information lost through compression. The next stage should freeze a residual-structure statistic, evaluate new numerical ranges, and compare suitable controls before making predictive or physical claims.

## 16. Lokalne i globalne - jak części tworzą wspólną strukturę

### PL

Projekt sprawdza, jak z lokalnych opisów odtworzyć całość i jaką rolę odgrywają relacje między częściami. Posługuje się kontrolowanym przykładem matematycznym: zlicza punkty trzech krzywych eliptycznych w arytmetyce ciał skończonych, a następnie buduje opis ich wspólnego obiektu. Lokalna pamięć przyjmuje postać krótkiej reguły odtwarzającej kolejne zliczenia. Połączenie tych reguł wymaga uwzględnienia składników związanych z pojedynczymi częściami, parami i całą trójką. Dzięki temu można dokładnie prześledzić, skąd bierze się informacja potrzebna na poziomie globalnym.

W osobnym teście parametry wyznaczono wyłącznie z czterech pierwszych zliczeń dla każdej z trzech krzywych. Otrzymany model poprawnie przewidział trzy następne globalne liczności, z błędami równymi zeru. Kontrole zmian współrzędnych sprawdziły, czy wynik zależy od struktury, czy od sposobu jej zapisania. Dodatkowy kontrprzykład pokazał, że symetria wzajemności sama nie gwarantuje dodatniości formy matematycznej używanej w opisie.

Badanie stanowi wykonywalny przykład znanych konstrukcji algebraicznych. Reguła globalnego iloczynu jest zadana w generatorze, dlatego wynik dotyczy konkretnej rodziny obiektów. Jego znaczenie polega na precyzyjnym rozwinięciu intuicji, że lokalna perspektywa może ujawniać część większej struktury. Odtworzenie całości wymaga odpowiednich danych, zgodności oraz właściwej reguły składania. Dalsze eksperymenty mają rozróżniać sumę, iloczyn i bardziej złożone zależności, a także wskazywać sytuacje, w których dostępna informacja nie pozwala jednoznacznie wyznaczyć całości.

### EN - Local and global - composing a shared structure from parts

This project examines how local descriptions can determine a larger object and why relations between parts matter. It uses a controlled mathematical setting: directly counting points on three elliptic curves over finite fields and constructing a description of their combined object. Local memory takes the form of a short recurrence for subsequent counts. Combining the recurrences requires contributions associated with individual parts, pairs, and the full triple. This makes the information needed at the global level explicit.

In a separate forecasting check, parameters were inferred only from the first four local counts for each curve. The resulting model predicted the next three global cardinalities with zero integer error. Coordinate-change checks tested whether the outcome depended on the underlying structure or its representation. An additional counterexample showed that spectral reciprocity alone does not ensure a positive mathematical form.

The package is an executable benchmark of established algebraic constructions. The product rule for global cardinalities is imposed by the generator. Its value lies in making a local-to-global intuition precise: reconstruction requires suitable data, compatibility, and the correct composition rule. Further experiments should distinguish disjoint sums, products, and constructions with dependencies, and identify cases where the available observations do not determine the whole uniquely. The current finite example does not provide a proof concerning the classical Riemann hypothesis.

