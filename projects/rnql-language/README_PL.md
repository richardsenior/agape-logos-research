# RNQL - język pytań i kontrola znaczenia

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

RNQL bada przejście od zdania do jawnie określonej operacji: co dane pytanie oznacza, jakiego kontekstu wymaga i kiedy można je poprawnie wykonać. Projekt łączy parser ograniczonego podjęzyka polskiego, opis gramatyki, typowanie operatorów i analizę profili użycia słów. Celem jest język, którego interpretację można prześledzić krok po kroku. Każda proponowana reguła znaczenia musi przejść kontrolę zgodności z zadaniem i dostępnym świadectwem wykonania, zanim zostanie uznana za obowiązującą.

W aktualnej kontroli oceniono 12 kandydatów na nowe reguły lub aliasy. Żaden nie spełnił wszystkich warunków zatwierdzenia nowego znaczenia. Jednocześnie kontrolowany przykład potwierdził możliwość przejścia od zdania do reprezentacji, ponownego odtworzenia zdania i wykonania jawnie zdefiniowanej operacji. Publiczna demonstracja polska korzysta z sześciu syntetycznych zdań. Wyniki pokazują działanie określonego języka oraz jego mechanizmu kwalifikowania hipotez, przy zachowaniu widocznej granicy między przygotowaną interpretacją a nowo rozpoznanym znaczeniem.

Badania profili gramatycznych korzystają z wcześniej oznaczonych ról składniowych i zamkniętego słownika. Kodowanie cech za pomocą liczb pierwszych służy ich odwracalnemu adresowaniu. Naukowy potencjał projektu dotyczy przejrzystego łączenia gramatyki, kontekstu i działania. Następnym krokiem jest jedna dobrze określona rodzina czynności, obejmująca wieloznaczność, nowe zdania i porównanie z mocną metodą leksykalną. RNQL może w ten sposób stać się narzędziem badania, kiedy uzasadnione jest wykonanie polecenia, a kiedy potrzebne jest doprecyzowanie.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Zakres paczki

Aktualny snapshot GROUNDED OPERATOR INDUCTION 0.3 zawiera również rdzenie RNQL 0.1 i DEPENDENCY INDUCTION 0.2.1. Wcześniejsze kontrakty i dokumentację zachowano w `history/`; brak powielonych ZIP-ów rodziców. Jest tu parser ograniczonego podjęzyka polskiego, EBNF, typowanie operatorów, profile UD, kodowanie cech i bramka awansu reguł sensu.

## Co naprawdę pokazują wyniki

Pełny historyczny wynik UD 0.2.1 znajduje się w `source/v003/sources/user_run/full_ud_2_18_results_v0_2_1.json`. Zadanie odszukuje ten sam klucz (lemat, UPOS) w zamkniętym słowniku na podstawie profilu użycia. Role gramatyczne są anotowanym wejściem. To nie indukcja całej gramatyki z surowego tekstu.

| Reprezentacja | PDB: unikalny top1 | PUD: unikalny top1 |
|---|---:|---:|
| Struktura | 403/6463 | 200/3942 |
| Sąsiedztwo | 452/6463 | 195/3942 |
| Role z leksyką sąsiadów | 582/6463 | 262/3942 |

Na PUD sama struktura zyskuje pięć trafień, na PDB przegrywa. Korpusów UD nie uruchamiano ponownie przy przygotowaniu tej paczki. Kod pierwszych jest odwracalnym adresem cech, nie odkrytym znaczeniem typu „2 = gradient”.

Nowy bieg bramki 0.3 odtwarza 12 kandydatów: 0 PASS, 7 ROUTE, 5 BLOCK. Kontrolowane zdanie angielskie przechodzi parser→render→parser i wykonuje jawny świadek operatora. To wynik dodatni dla własnego podjęzyka i ujemny dla awansu nowych aliasów.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

## Publiczny przykład polski

```bash
python examples/native_public_demo.py
```

Demonstracja korzysta z sześciu jawnych zdań syntetycznych, podanych przez publiczny konstruktor runtime. **Nie odtwarza historycznego eksperymentu 10 000 słów.** Prywatny korpus 947 fragmentów rozmów i jego manifest zostały wyłączone. Kod badawczy pozostał niezmieniony; uruchomienie dawnego `NativeRuntime()` bez własnego korpusu wymaga tego brakującego prywatnego wejścia. Demonstracja nie zastępuje prywatnego pliku innymi danymi pod tą samą nazwą.

Pełna kampania UD wymaga przypiętych danych opisanych w `history/v0021/` i `source/v003/src/rnql_dependency_induction/sources.py`. Dołączono małe syntetyczne przykłady CoNLL-U, a nie prywatny eksport rozmów.

## Najbliższy krok

Jedna rodzina czynności z wieloznacznością: rama gramatyczna → typ → wymagany kontekst → poprawne wykonanie lub odmowa. Porównanie z silnym baseline leksykalnym na nowych zdaniach.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).
