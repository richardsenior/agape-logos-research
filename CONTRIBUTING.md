# Dodawanie i rozwijanie prac

Celem jest rosnący katalog prac, których twierdzenia da się sprawdzić.
Nie trzeba mieć ukończonej teorii. Potrzebne jest jasno postawione pytanie,
wykonywalny model lub dowód oraz uczciwie opisane ograniczenie.

## Nowa praca

1. Utwórz kandydata:

   ```bash
   python tools/new_project.py moj-projekt --title "Nazwa projektu" --title-en "Project title"
   ```

2. W `incoming/moj-projekt/` dodaj kod, konfigurację, dane do małego odtworzenia
   lub dokładny przepis ich uzyskania oraz właściwe pliki licencji.
3. Wypełnij `PROJECT.json`. Każde twierdzenie ma jeden status epistemiczny,
   plik dowodowy i zakres ograniczenia. Nie nazywaj wyniku testowego dowodem
   analitycznym. Nie nazywaj walidacji wykorzystanej przy wyborze modelu
   niezależnym końcowym testem.
4. W `PROVENANCE.json` wpisz pochodzenie, wersję i SHA-256 materiałów oraz
   wykonane zmiany. Wynik starego eksperymentu oznacz jako archiwalny.
   Nowa autorska praca bez wcześniejszej publikacji może mieć w `sources` wpis
   `{"kind":"original","path":"src","version":"0.1.0"}`. Nie trzeba tworzyć
   fikcyjnego URL, żeby zarejestrować nowe źródło.
5. Uruchom co najmniej jedną kontrolę rozróżniającą proponowany mechanizm od
   prostszego wyjaśnienia: baseline, przestawienie, ablację, kontrprzykład albo
   nowy zakres danych. Dla pracy czysto formalnej podaj założenia i kroki dowodu.
6. Przejrzyj wynik merytorycznie. Można zachować pracę z wynikiem negatywnym,
   jeżeli ograniczenie jest precyzyjne i odtwarzalne.
7. Włącz kompletną paczkę i odśwież katalog:

   ```bash
   python tools/promote_project.py moj-projekt
   python tools/validate_repository.py
   python tools/catalog.py --check
   ```

Promocja jest techniczną rejestracją. Nie rozstrzyga, czy praca jest nowa ani czy
jej wnioski są naukowo poprawne. Autor lub recenzent odpowiada za tę ocenę.
Formularz zgłoszenia `Nowa praca naukowa` pomaga opisać propozycję przed kodowaniem.

## Kolejna wersja istniejącego projektu

- Zachowaj działający punkt wejścia; wyraźnie nazwij nową wersję.
- Opisz zmianę pytania, modelu, danych i głównej miary.
- Nie zastępuj starego wyniku innym pod tą samą nazwą, jeśli zmieniła się semantyka.
- Dopisz rozróżnienie wyniku historycznego i świeżej kontroli do README i manifestu.
- Zaktualizuj źródła, `verification` i katalog przez `python tools/catalog.py`.
- W PR wymień znane regresje i przypadki, których nie sprawdzono.

## Punkt wejścia

W `entrypoints` używamy tablicy argumentów, np.:

```json
{
  "name": "quick-check",
  "command": ["python", "reproduce.py"],
  "cwd": ".",
  "kind": "smoke",
  "timeout_seconds": 180
}
```

Ścieżki są względne wobec projektu. Nie wpisuj ścieżek z własnego komputera.
Krótki test ma weryfikować zachowanie lub rachunek, a nie tylko wypisywać PASS.
Pełne droższe eksperymenty oznacz `reproduce`; proste demonstracje `demo`.

## Materiały źródłowe

Zachowuj autorstwo i licencje. Do publicznej kolekcji dodawaj dane mające
określone pochodzenie i zakres użycia. Prywatne rozmowy, identyfikatory osób,
hasła i tokeny nie są danymi potrzebnymi do publikacji kodu naukowego.
Jeżeli historyczny wynik wymaga wejścia, którego nie można dołączyć, nazwij tę
granicę; nie podmieniaj go po cichu na dane syntetyczne.

## Opisy PL/EN i licencja nowych prac

Szablon zawiera pełny LICENSE AGPL-3.0-or-later dla nowego kodu autorskiego,
README_PL/README.md, README_EN oraz THIRD_PARTY_NOTICES.md. Uzupełnij zarówno
opis polski, jak i angielski; propozycja długości to około 200 słów na język.
Usuń status szablonu dopiero po wpisaniu rzeczywistych informacji.

Wkład do autorskiego kodu tej kolekcji jest zgłaszany na AGPL-3.0-or-later.
Dodawaj wyłącznie materiały, do których możesz udzielić wskazanych uprawnień;
zachowaj odrębne licencje i atrybucje komponentów zewnętrznych. Pliki wymagające
lokalnego uzyskania oznacz w PUBLICATION_EXCLUDES.json i przygotuj odtwarzalny
import. Nie zapisuj wyniku PASS dla nieuruchomionego eksperymentu.

Publiczna atrybucja projektu: Agape Logos, https://www.agapelogos.pl.
