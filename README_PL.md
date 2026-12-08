# Agape Logos - Research Collection

**Pamięć, kolejność i relacje: 16 projektów obliczeniowych z jawnymi wynikami i ograniczeniami.**

[www.agapelogos.pl](https://www.agapelogos.pl) · [English](README_EN.md) · [Katalog PL](docs/CATALOG.md) · [Katalog EN](docs/CATALOG_EN.md)

Kolekcja obejmuje minimalne modele pamięci, identyfikację dynamiki i histerezy,
gramatyki relacyjne, rekonstrukcję z częściowych obserwacji oraz benchmarki
arytmetyczne i fizyczne. Każdy projekt zawiera kod, opis po polsku i angielsku,
punkt uruchomienia, zapis kontroli i wyraźnie określone granice interpretacji.

**Wydanie 2026.12.08.** Autorski kod i nowe materiały: **AGPL-3.0-or-later**.
Wcześniejsze MIT i licencje cudzych materiałów pozostają w określonym zakresie;
szczegóły: [zakres licencji](LICENSE_SCOPE.md) i [atrybucje](THIRD_PARTY_NOTICES.md).
Publiczna atrybucja: **Agape Logos**.

## Ocena naukowa i opisy na stronę

- [Osobna ocena wartości naukowej - PDF](docs/SCIENTIFIC_VALUE_PL.pdf).
- [Ta sama ocena - Markdown](docs/SCIENTIFIC_VALUE_PL.md).
- [Opisy PL/EN wszystkich 16 projektów](website/PROJECTS_PL_EN.md).
- [Materiały do witryny: Markdown, JSON i gotowe HTML](website/README.md).
- [Lokalne i globalne: przekroje, relacje zgodności i składanie](docs/LOCAL_GLOBAL.md).

Najwyższy priorytet dalszych prac mają **Genesis**, **Hysteretic Law Decoder**,
**Dimension Birth Atlas** oraz **walidacja dynamiki na pomiarach**. Jest to
priorytet badań, nie deklaracja potwierdzonej nowości. Pozostałe projekty
obejmują wartościowe prototypy, narzędzia i laboratoria hipotez. Znane błędy
oraz wyniki negatywne są częścią dokumentacji i odtwarzalnych kontroli.

## Uruchomienie

Użyj Pythona 3.12 i osobnego środowiska. Z katalogu głównego repozytorium:

```bash
python -m venv .venv
```

Aktywacja: `.\.venv\Scripts\Activate.ps1` w PowerShell albo
`source .venv/bin/activate` w Linux/macOS. Następnie:

```bash
python tools/run_project.py hysteresis-decoder --list
python tools/run_project.py hysteresis-decoder --install --mode reproduce
```

Każdy folder `projects/<id>/` jest samodzielny i ma własne README PL/EN,
licencję oraz instrukcję. **Measured Dynamics wymaga lokalnego importu
Silverbox**: [instrukcja](projects/measured-dynamics/external_data/README.md).
Brak zewnętrznych danych jest zgłaszany jako blokada, nie jako wynik PASS.

## Co faktycznie sprawdzono

Ponownie wykonano wskazane kontrole wszystkich 16 projektów na tej samej
wersji i danych. Każdy projekt ma indeks `verification/release-2026-12-08/INDEX.json`.
To sprawdzenie odtwarzalności, a nie niezależna replikacja na nowych obiektach.
Nie wszystkie historyczne kampanie zostały ponowione. Szczegóły i pominięty
zakres zapisano osobno przy każdej pracy.

`passed` może oznaczać poprawne odtworzenie kontrprzykładu lub wyniku ujemnego.
Przykłady to spadek jakości tomografu po permutacji portów oraz potwierdzony
błąd części kompozycji w gramatyce nieliniowej. Katalog nie zmienia takich
wyników w dowód uniwersalnej teorii ani potwierdzenie przewagi nad literaturą.

## Dodawanie kolejnych prac

```bash
python tools/new_project.py nowa-praca --title "Nazwa projektu" --title-en "Project title"
```

Szablon w `incoming/` zawiera licencję AGPL, opisy PL/EN i miejsce na źródła,
kontrole oraz ograniczenia. Uzupełnij rzeczywisty wkład i warunki cudzych danych.
Po merytorycznym przeglądzie:

```bash
python tools/promote_project.py nowa-praca
python tools/validate_repository.py
python tools/catalog.py --check
```

Szczegóły: [CONTRIBUTING.md](CONTRIBUTING.md) / [CONTRIBUTING_EN.md](CONTRIBUTING_EN.md).

## GitHub i osobne paczki

```bash
python tools/export_packages.py
```

Powstają samodzielne ZIP-y z licencją i oboma językami. Eksporter respektuje
`PUBLICATION_EXCLUDES.json`, więc lokalny import pomiarów nie dodaje ich z
powrotem do publicznego wydania. Instrukcje: [GitHub PL/EN](docs/GITHUB_UPLOAD.md).
GitHub Actions sprawdza strukturę i katalog; osobny workflow pozwala uruchomić
wybrany projekt. Lokalny test nie jest wynikiem z serwera GitHub.

## Pochodzenie i zmiany wydania

[PROVENANCE.json](PROVENANCE.json), [opis zmian](docs/RELEASE_CHANGES.md),
[macierz licencji](docs/LICENSE_MATRIX.md) i `CHECKSUMS.sha256` opisują aktualny
zakres. Historyczne skróty źródeł są oddzielone od sum obecnego wydania.
Rdzenie modeli zachowano; zmiany atrybucji wewnątrz archiwów zmieniają ich bajty.
Prywatne eksporty rozmów i prywatny korpus RNQL nie są częścią kolekcji.

Opisy, porównania i pakowanie przygotowano z pomocą AI. Każdy wynik ma wskazany
zakres oraz źródła; statusy twierdzeń opisuje [SCIENTIFIC_STATUS.md](docs/SCIENTIFIC_STATUS.md).
