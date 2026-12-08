# Strumienie relacyjne - od zdarzeń do struktury

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Jak odtworzyć strukturę układu, mając do dyspozycji jedynie kolejne obserwacje jego zachowania? Projekt analizuje sesje zdarzeń i próbuje odzyskać graf przejść, określoną geometrię dyskretną oraz stabilne pętle. Bada także transport pojedynczego bitu, czyli sposób, w jaki binarna cecha zmienia się podczas przechodzenia przez układ. Algorytm otrzymuje identyfikatory stanów, granice sesji i wartości bitu, lecz nie dostaje gotowego grafu ani informacji o rodzaju obserwowanej sesji.

Ponowne wykonanie ewaluatora odtworzyło wyniki dla wszystkich 24 zapisanych światów, z identycznym plikiem prognoz. Dodatkowe interwencje na jednym świecie kontrolnym pozwoliły sprawdzić, z czego korzysta metoda. Jednolita zmiana nazw stanów zachowała rezultat. Pomieszanie kolejności zdarzeń zniszczyło stabilną relację, natomiast pomieszanie samych bitów pozostawiło rozpoznaną geometrię, ale usunęło poprawny transport informacji. Rozdzielenie tych efektów pokazuje, że odtworzenie struktury przejść i odtworzenie pamięci drogi są odrębnymi zadaniami.

Wszystkie badane światy pochodzą jednak z jednej rodziny syntetycznego generatora. Ważnym założeniem jest również trwała tożsamość stanów między sesjami: system otrzymuje gotowe, zgodne identyfikatory. Dalsze badania powinny objąć niezależne generatory, ciągłe sygnały bez takich etykiet oraz porównanie z prostymi modelami przejść. Projekt stanowi platformę do sprawdzania, jakie informacje o relacji można odzyskać z historii zdarzeń i jakie dodatkowe dane są do tego potrzebne. Szczególnie istotna jest możliwość oddzielnego testowania wpływu kolejności, nazewnictwa oraz przenoszonej informacji.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Cel

Odtworzenie grafu przejść, określonej geometrii dyskretnej, stabilnej pętli i transportu bitu z sesji obserwacji. Algorytm nie dostaje grafu ani etykiet typów sesji. Dostaje jednak dyskretne, globalnie trwałe ID stanów, granice sesji i bit sparowany z każdą obserwacją.

## Wartość i granice

W audycie 24 zapisane światy odtworzono dokładnie, z identycznym plikiem prognoz. Światy pochodzą z jednego zaprojektowanego generatora; nie są zewnętrznym pomiarem. Weryfikator 471 PASS obejmuje głównie hashe, schemat i zapisane certyfikaty, a nie 471 niezależnych doświadczeń.

Nowa kontrola jednego świata pokazuje: globalna bijekcja nazw zachowuje wynik; tasowanie par (stan,bit) niszczy stabilną relację; tasowanie samego bitu zachowuje geometrię, ale niszczy stabilny transport; różne słowniki ID w sesjach niszczą wspólną tożsamość stanów. Te kontrole ponownie wykonano podczas pakowania.

Status `MEMORIZATION_REJECTED` odnosi się wyłącznie do zamrożonego języka reguł zależnych od długości orbity. Nie jest ogólnym dowodem uczenia na pamięć.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

## Odtworzenie wszystkich 24 przypadków

```bash
python reproduce.py --full
```

Tworzy roboczą kopię, uruchamia niezmieniony ewaluator i porównuje wszystkie bajty prognoz z archiwalnym wynikiem. Nie odtwarza 312 prób kampanii szumowej ani wszystkich wcześniejszych gate'ów. Dane `source/v029e/public/worlds/` są syntetyczne. `source/v029e/private/TRUTH.json` zawiera ukrytą prawdę generatora — nie prywatne dane człowieka. Ewaluator nie czyta tego pliku.

## Najbliższy krok

Niezależny generator, obserwacje ciągłe bez gotowego globalnego ID i porównanie z prostą macierzą przejść oraz klasyczną faktoryzacją grafu.

## Licencja

W oryginalnej paczce nie było osobnego pliku licencji. Nie nadano nowej licencji tym źródłom. Autor/posiadacz praw może uzupełnić ją przed publicznym udostępnieniem.
