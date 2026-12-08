# Dopasowanie v0.26A do współczesnych badań — tylko struktury nieprzypadkowe

## Zasada selekcji

Uwzględniono wyłącznie formalizmy, w których relacje lokalne i globalne są połączone twierdzeniem, transformacją lub dokładną tożsamością. Pominięto analogie polegające wyłącznie na podobieństwie wykresów, doborze cyfr, dopasowaniu pojedynczych zer do pojedynczych liczb pierwszych albo ręcznym ustawieniu znanych stałych.

## 1. Tate/Poisson: lokalne miejsca → globalne równanie funkcyjne

Najbliższy znany matematyczny odpowiednik meta-kompilatora stanowi analiza harmoniczna arytmetyki:

- lokalne komponenty;
- globalny produkt/calka zeta;
- transformacja Fouriera;
- sumowanie Poissona;
- równanie funkcyjne jako zgodność obiektu i jego odbicia.

To uzasadnia kierunek:

```text
lokalne generatory
→ globalny fold
→ dualna reprezentacja
→ mirror contract
```

Nie uzasadnia jeszcze fizycznej interpretacji adeli jako eteru.

## 2. Connes: formuła jawna jako ślad

W programie nieprzemiennej geometrii formuły jawne teorii liczb są interpretowane jako formuła śladu na przestrzeni klas adeli, a zera krytyczne jako spektrum absorpcyjne. Dla MRK najważniejsza zgodność brzmi:

```text
primes / prime powers = strona cykli
zeros = strona spektralna
explicit formula = kontrakt kompilacji
```

To wspiera zakaz przypisywania `p_n ↔ ρ_n` punkt po punkcie.

## 3. Weil positivity

Samo odbicie `s↔1-s` nie wystarcza do RH. Program dodatniości Weila pokazuje, że potrzebny jest dodatkowy warunek dodatniości odpowiedniego funkcjonału lub śladu. W języku MRK jest to kandydat na:

```text
legalny globalny fold bez ujemnego residualu stabilności
```

W v0.26A dodatniość pozostaje otwartą bramką.

## 4. Zeta Spectral Triples 2025

Najnowszy kierunek Connesa, Consani i Moscoviciego buduje samosprzężone operatory z obciętych produktów Eulera po pierwszych i otrzymuje numeryczne widma bliskie niskim zerom zety. Autorzy wyraźnie zaznaczają, że dowód zbieżności prowadziłby do RH, lecz nie został jeszcze uzyskany.

Dla v0.26A jest to ważne, ponieważ realizuje wzorzec:

```text
skończona warstwa pierwszych
→ operator
→ widmo
→ granica wymagająca dowodu
```

To jest dokładnie poziom, na którym powinna działać przyszła bramka `v0.26B`: bez wprowadzania zer do treningu i bez dopasowania pojedynczych modów.

## 5. Bost–Connes

System Bosta–Connesa pokazuje, że arytmetyka może tworzyć rzeczywisty układ `C*`-dynamiczny, którego funkcją partycji jest zeta Riemanna i który ma przejście fazowe oraz spontaniczne łamanie symetrii.

To wspiera możliwość:

```text
teoria liczb
→ dynamika
→ termodynamika
```

Nie dowodzi, że ten konkretny system jest fizyką Wszechświata.

## 6. `GL(n)` i Poisson wyższej rangi

Rozwinięcia Godementa–Jacqueta i współczesne formuły Poissona/Voronoia dla `GL(n)` pokazują, że wzorzec:

```text
lokalny kernel
↔ dualny kernel
↔ globalna funkcja L
```

skaluje się do reprezentacji wyższej rangi. To jest matematycznie lepsze źródło dla „bogatszych warstw” niż arbitralne przypisanie `SU(n)` do numeru poziomu.

Wniosek v0.26A:

- arytmetyczny meta-kompilator powinien najpierw mówić językiem reprezentacji `GL(n)`/funkcji `L`;
- sektor `SU(n)` może pojawić się dopiero po wybraniu jednostkowej rzeczywistej formy i domknięcia odpowiedniej algebry.

## 7. Wilson: plaquette i holonomia

Lattice gauge theory Wilsona umieszcza transport na krawędziach, a lokalną krzywiznę/akcję odczytuje z zamkniętych pętli plaquette. Jest to głęboko zgodne z komórką v0.25D–F:

- cztery granice;
- droga bezpośrednia i alternatywna;
- holonomia twarzy;
- nieabelowy porządek składania.

Jednak v0.26A kompiluje tylko tę kinematykę. Działanie, metryka i sprzężenia nie wynikają jeszcze z arytmetycznego jądra.

## 8. Co odrzucono

Nie włączono do jądra:

- BBP jako dowodu fundamentalności π;
- Fibonacciego jako uniwersalnej skali fizycznej;
- dopasowań zer do atomów lub cząstek;
- numerologii `3,4,8,12` bez twierdzenia generującego;
- ustawiania `Re(s)=1/2` w definicji operatora i nazywania tego dowodem;
- `SU(n)` wybranego na podstawie numeru warstwy;
- wykresów podobieństwa bez holdoutu i kontroli błędnego lustra.

## 9. Najmocniejsze zgodności

| MRK v0.26A | Znany formalizm |
|---|---|
| strukturalny kod wykładników pierwszych | jednoznaczność faktoryzacji |
| fazowe odbicie struktury | charaktery multiplikatywne / Mellin |
| lokalny–globalny fold | produkt Eulera |
| mirror | Poisson / theta / równanie funkcyjne |
| cykle ↔ spektrum | formuła jawna / trace formula |
| residual stabilności | dodatniość Weila — kandydat |
| arytmetyka → dynamika | system Bosta–Connesa |
| bogatsze reprezentacje | `GL(n)` i funkcje automorficzne `L` |
| twarz i holonomia | lattice gauge plaquette |

## 10. Granica uczciwej tezy

Dzisiejszy wynik nie brzmi:

> teoria liczb została już skompilowana do całej fizyki.

Brzmi:

> znaleziono mały arytmetyczno-relacyjny kernel, który bez wpisania wartości generuje trzy fundamentalne niezmienniki przepływu, domknięcia i pamięci; z tego samego kernelu kompiluje lokalną komórkę v0.25, strukturę liczb, jej spektralne odbicie oraz dokładne kontrakty lokalno-globalne. Znana matematyka pokazuje wiarygodne drogi od tych kontraktów do operatorów, dynamiki i teorii cechowania, lecz wybór działania, metryki i rzeczywistej fizyki pozostaje otwarty.
