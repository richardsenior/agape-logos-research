# 5. Analiza negatywnej bramy pomiarowej

## 5.1. Co dokładnie nie przeszło

v0.8A nie wykazało, że zamrożony operator relacyjny generuje konieczne nowe piętro w niezmodyfikowanych sygnałach Silverbox lub Cascaded Tanks.

Niepowodzenie ma dwie różne postacie.

### Silverbox: brak dostatecznie dużego residualu

Kandydackie osie są stabilne numerycznie, lecz ich zyski są rzędu promili. Najprostsza interpretacja brzmi: w tej karcie i przy tym odczycie baza z portem już zawiera prawie całą informację dostępną dla zamrożonego liftu.

### Cascaded Tanks: sygnał lokalny bez niezmienniczego mechanizmu

Głębokość 2 daje silniejszy sygnał okienkowy, ale:

- zmienia znak między środowiskami;
- nie przewyższa matched-random w development;
- prawie nie odróżnia się od topology-destroyed control na holdoucie;
- destabilizuje ciągły free-run.

Nie jest to „prawie zaliczone piętro”. To kandydat, który pokazuje, dlaczego pełny certyfikat jest potrzebny.

## 5.2. Czy próg był zbyt wysoki?

Obniżenie progu MDL nie rozwiązałoby problemu Cascaded Tanks:

- środowisko ujemne pozostałoby ujemne;
- matched-random pozostałby silniejszy;
- topology margin nadal nie zostałby osiągnięty;
- free-run nadal byłby ujemny.

Dlatego następnym krokiem nie powinno być mechaniczne obniżanie progów.

## 5.3. Czy model jest zbyt słaby?

Kontrole dodatnie pokazują, że w tej samej przestrzeni zmierzonych stanów model rozpoznaje rangę 1 i 2. Ograniczenie leży więc nie wyłącznie w klasyfikatorze osi.

Pozostają co najmniej cztery możliwości:

1. badane układy nie wymagają nowego piętra dla tego zadania predykcyjnego;
2. baza i port już absorbują informację wyższego rzędu;
3. dwunastoelementowa karta opóźnieniowa nie jest właściwym przekrojem;
4. zamrożony operator `R` z domeny syntetycznej nie jest właściwą relacją dla danych pomiarowych.

v0.8A nie rozstrzyga między nimi.

## 5.4. Ciemny most na głębokości 2

Cascaded Tanks jest interesujące, ponieważ głębokość 1 nie emituje osi, a głębokość 2 ma spójny kierunek i dodatni sygnał w trzech środowiskach. Można to interpretować jako hipotezę ciemnego mostu:

\[
z^{(0)}\xrightarrow{\mathcal R}z^{(1)}
\xrightarrow{\mathcal R}z^{(2)},
\]

przy czym `z^(1)` nie jest samodzielnym odczytem, lecz transportuje informację potrzebną dopiero na `z^(2)`.

Obecny wynik nie certyfikuje tego mostu, bo sygnał `z^(2)` nie jest swoisty i nie przeżywa free-runu. Wartość diagnostyczna polega na wskazaniu, że przyszły operator discovery powinien dopuszczać ciemne etapy pośrednie, ale musi je potwierdzać przez transfer, a nie samą poprawę okienkową.

## 5.5. Dlaczego negatywny wynik jest wartościowy

Gdyby model automatycznie przyjął depth-2 na podstawie `10.75%` poprawy holdoutu, otrzymalibyśmy pozornie imponujący wynik. Dalsze kontrole pokazują jednak, że:

\[
10.75\%\ \text{teacher-forced}
\not\Rightarrow
\text{konieczny nowy wymiar}.
\]

v0.8A demonstracyjnie oddziela:

- korelację;
- dodatkową pojemność;
- swoistość topologiczną;
- stabilność środowiskową;
- długookresową zdolność transportu.

## 5.6. Decyzja

Nie przebudowywać jądra i nie dopisywać surowej osi Tanks do globalnego atlasu. Zachować ją wyłącznie jako odrzucony przykład diagnostyczny dla projektowania v0.8B.
