# Liczby pierwsze bliźniacze - struktura, przerwy i pamięć

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Projekt bada strukturę liczb pierwszych przez układ par otaczających wielokrotności sześciu. Dla liczb 6k−1 i 6k+1 zapisuje dwa bity wskazujące ich pierwszość. W tym obrazie para bliźniacza otrzymuje kod 11, a obie liczby złożone kod 00; para 3 i 5 stanowi osobny wyjątek. Pierwszość wyznacza sito, natomiast reprezentacja pozwala analizować kolejność, sąsiedztwo i odległości między zdarzeniami. Metafora „DNA liczb” odnosi się tutaj do zapisu struktury i historii kolejnych przekształceń tego kodu.

Weryfikacja objęła milion komórek oraz wielowarstwową selekcję, porównaną z dwudziestoma przestawieniami kolejności. Pokazała, że wzrost udziału par bliźniaczych w głębszych warstwach w dużej mierze wynika z samej reguły wyboru. To pozwala postawić precyzyjniejsze pytanie: jaka informacja o pierwszych pozostaje ponad efekt sita, lokalnej gęstości i selekcji? Zachowanie długości przerw i granic badanego zakresu umożliwia odwrócenie operacji usuwania pustych komórek, która bez tej pamięci traciłaby część informacji.

Projekt łączy eksperymenty na ciągach z kontrolami matematycznych modeli bram. Analogia między bliźniaczymi pierwszymi a bramą półprzewodnika pozostaje hipotezą wymagającą określenia mierzalnej odpowiedzi fizycznej. Obecna wartość leży w odtwarzalnych testach, jawnych kontrprzykładach i sposobie rozliczania informacji traconej podczas kompresji. Kolejny etap to sprawdzenie z góry ustalonych miar na nowych zakresach liczb oraz porównanie ich z odpowiednio dobranymi modelami kontrolnymi.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status

**Laboratorium hipotez i odtwarzalnych kontroli, nie dowód RH ani model potwierdzonego półprzewodnika.** Zachowuje kod 6k±1, badanie kolejności, matematyczne tożsamości oraz przydatne kontrprzykłady. Snapshoty 31B i 31L zawierają oryginalny kod i wyniki operatorowe; trzeba zachować ich ograniczenia.

## Kod i świeże kontrole

Komórka ma bity `a=1_P(6k−1)` i `b=1_P(6k+1)`. `11` oznacza parę bliźniaczą, `00` dwa końce złożone. Pierwszość jest wejściem do reprezentacji. Usuwanie 00 jest odwracalne tylko przy zachowaniu przerw i granic zakresu. Wyjątek (3,5) nie należy do tej siatki.

Nowe sito odtwarza milion komórek: 00=625068, 01=168430, 10=168587, 11=37915. Sześciowarstwowa reguła cięcia i renumeracji daje na warstwie 5 udział 11 w aktywnych 0,720930; 20 przestawień zachowujących liczności daje średnio 0,720488. Pozostaje 87 komórek. Sam głęboki wzrost jest przede wszystkim skutkiem selekcji. Pierwszy krok zachowuje odchylenie wymagające kontroli względem sita i lokalnej gęstości.

## Co zachowano z 31B i 31L

- Zastosowanie zbieżności Bruna do pewnych norm; brak automatycznego przeniesienia oszacowania na pochodną.
- Odtwarzalny kontrprzykład niepasywności |Theta|≈649, 165 dla konkretnej odpowiedzi międzybramowej.
- Granice lokalnej dodatniości, zgodności rozszerzeń i kompresji.
- W 31L „twin” oznacza także symetryczne punkty ±r, których nie wolno utożsamiać z pierwszymi p, p+2.

Tożsamości Haara i iloczynu Eulera są klasyczne. Kryteria zbudowane z xi i jej pochodnej mają wcześniejsze odpowiedniki w literaturze; ich użycie nie jest samoistnym dowodem RH. Niewykonany transfer do półprzewodnika pozostaje hipotezą.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

## Zakres domyślnego przebiegu

Wykonuje `root_controls.py`, `audit_twin_claims.py` i `audit_dna_sequence.py` na nowo generowanych danych. Nie potrzebuje prywatnych rozmów ani dawnych niedostępnych skryptów. Odtwarza jawną regułę DNA, nie nieodzyskany historyczny model predykcyjny AUROC. Nie powtarza całej siatki 500 000 ani pełnej kampanii 31L.

```bash
python audit/plot_dna.py
```

Po `reproduce.py` generuje wykres z aktualnych wyników. Pełne oryginalne programy są w `source/v031b/` i `source/v031l/`. 31L częściowo odczytuje zapisane tabele; sam jego replay nie jest wyprowadzeniem jądra od początku.

## Najbliższy krok

Zamrozić jedną miarę przewagi bliźniaczych ponad lokalne sito i trend gęstości, następnie sprawdzić nowe zakresy liczb. Dla bramy fizycznej najpierw trzeba zdefiniować operator, jednostki i obserwablę oraz dobrać pary kontrolne.

## Licencja

W oryginalnych 31B/31L nie znaleziono osobnego pliku licencji; nie nadano nowej licencji ich źródłom. Referencje naukowe pozostają w oryginalnych REFERENCES.md.
