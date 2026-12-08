# FLOW–RETURN–LIFT — stałe matematyczne, powrót i pamięć

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

FLOW–RETURN–LIFT bada związki między przepływem, powrotem do wcześniejszego stanu i rozbudową pamięci potrzebnej do przewidywania. W centrum projektu znajduje się pytanie, jak znane stałe i funkcje matematyczne pojawiają się w prostych procesach obliczeniowych. Poszczególne konstrukcje prowadzą do liczby e, liczby π, złotej proporcji oraz sinusa i cosinusa, bez wpisywania rozwinięć dziesiętnych tych wartości do generatora. Ich źródłem są określone reguły składania zmian, obrotu i rekurencji.

W przeprowadzonych kontrolach odtworzono zbieżność tych konstrukcji oraz sprawdzono ich zależność od rozdzielczości i przyjętego zegara. Eksperymenty pokazują, jak dokładność wyniku zmienia się wraz ze sposobem wykonywania kolejnych kroków. Osobno zbadano, które części mechanizmu rzeczywiście wpływają na wynik. Kontrola odłączenia jednego kanału pokazała, że jego obecność nie jest konieczna dla części rezultatów. Pomaga to precyzyjnie ustalić, co wynika z przepływu, a co zostało wcześniej zapisane w architekturze.

Projekt rozwija także rozróżnienie między pamięcią przechowywaną, aktywnie wykorzystywaną i potrzebną do prognozowania. Wyniki są konstrukcjami warunkowymi: zależą od wybranej algebry, metryki, normalizacji czasu i reguł rozbudowy modelu. Ich znaczenie polega na pokazaniu tych zależności w uruchamialnym kodzie i poddaniu ich kontrolom. Kolejnym etapem jest jeden wspólny mechanizm, w którym zachowana historia wpływa na dalszy przepływ, oraz sprawdzenie odporności uzyskiwanych zależności na zmianę sposobu opisu.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Odtwarzalne wyjścia bez wpisania cyfr stałych do generatora.
- Rozróżnienie rangi predykcyjnej, pamięci zachowanej i aktywnej; jawne progi histerezy.

### Granice

- Klasa algebry, metryka, zegar i architektura LIFT są wejściem.
- Trzy granice nie są dowodem, że sama pamięć i kolejność jednoznacznie wybierają wszystkie stałe.
- POINTED25B–F i Genesis26A są odrębnymi gałęziami; nie tworzą automatycznie jednej chronologii.

## Uruchomienie

Wymagany Python 3.11 lub nowszy. Z katalogu tego projektu:

```bash
python -m venv .venv
# Aktywuj środowisko .venv odpowiednio dla swojego systemu.
python -m pip install -r requirements.txt
python run_checks.py
```

`run_checks.py` uruchamia opisane kontrole odtwarzalności w tym wydaniu; nie utożsamia ich z pełną kampanią źródłową. Wynik jest w `verification/latest.json`. Szczegóły w `audit/`; niezmieniony kod badawczy w `source/`.

## Dane i oryginalne wyniki

Dołączono wymagane małe dane oraz zapisane wyniki. W podkatalogach `source/` pozostają oryginalne README z historycznymi komendami i werdyktami. Audyt może je zawężać. Historyczne manifesty dotyczą oryginalnych paczek; aktualne pliki i zmiany określają `PROVENANCE.json` oraz `CHECKSUMS.sha256`. Część zbędnych kopii rodziców i cache usunięto. Nie zmieniono naukowego rdzenia.

## Następny krok

Jeden zamrożony mechanizm z treścią residualu wpływającą na przyszły przepływ, interwencje w kolejność i legalne zmiany zegara.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [pointed25b](https://drive.google.com/file/d/1yqyURse4TePSQ4IBbob5znPnrfotllhR/view)
- [carry25c](https://drive.google.com/file/d/1hf7eygzXVw4_iT1w9CAg_q1YnZU2KT5X/view)
- [return25d](https://drive.google.com/file/d/1h2zOvUEltZqkqes51Ss4VpgB8HeBWG8_/view)
- [escrow25f](https://drive.google.com/file/d/1dofxC2oiHMQrMqquORW9rvGSjzWNpJAU/view)
- [genesis26a](https://drive.google.com/file/d/1UV7GHwfixy9h9520c0qixOUNHLXBfCa4/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
