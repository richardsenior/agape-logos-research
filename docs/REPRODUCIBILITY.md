# Odtwarzalność i zakres sprawdzeń

Wydanie przygotowano w Python 3.12 na Linux. Rzeczywiste wersje widocznych
bibliotek są w [ENVIRONMENT.json](../verification/ENVIRONMENT.json).
Projektowe `requirements.txt` opisują zależności do instalacji; bibliotek,
venv i cache nie spakowano do repozytorium.

## Cztery osobne rodzaje sprawdzenia

| Rodzaj | Co potwierdza |
| --- | --- |
| Integralność snapshotu | Wybrane pliki odpowiadają zadeklarowanym źródłom i zmianom |
| Uruchomienie paczki | Zadeklarowana komenda działa z przygotowanego folderu |
| Reprodukcja wyniku | Kod z wejściem odtwarza daną obserwację w jej zakresie |
| Niezależna kontrola | Nowe wejście, kontrprzykład lub baseline sprawdza konkretną interpretację |

Nie należy sumować tych kontroli w jedną liczbę „odkryć” ani utożsamiać
integralności hashy z potwierdzeniem teorii. Szczegóły każdego projektu podaje
`verification` w PROJECT.json. Odczyt starego JSON jest odczytem, nie nowym
eksperymentem na pierwotnych danych.

## Reprodukcja

```bash
python tools/run_project.py ID --list
python tools/run_project.py ID --install --mode auto
```

Zastąp `ID` jednym z identyfikatorów w katalogu. Dłuższe próby są dostępne przez
`--mode reproduce` albo jawne `--entrypoint`. Narzędzie używa listy argumentów,
nie uruchamia poleceń przez shell. Zapis lokalnego uruchomienia trafia do
`verification/local-runs/` i nie zastępuje oryginalnego raportu weryfikacji.

Python 3.12/Linux jest sprawdzonym środowiskiem tego wydania. Ścieżki skryptów
pakujących są przenośne, ale całej kolekcji nie sprawdzono osobno na Windows
ani każdej możliwej wersji zależności. Wykorzystaj odrębne środowisko dla
wybranego projektu, jeśli jego oryginalne zależności tego wymagają.

## Materiały niedołączone

Prywatne rozmowy i prywatny korpus RNQL10k nie są publicznymi wejściami
tej paczki. Kod i oznaczenie zależności pozostają. Syntetyczny przykład nie
jest podpisany jako odtworzenie usuniętego historycznego korpusu.

Publiczne wejścia pomiarowe i syntetyczne światy zachowano tam, gdzie są
potrzebne do deklarowanej reprodukcji. Warunki licencyjne i atrybucje danych
znajdują się przy projektach.

## Sprawdzenie narzędzi kolekcji

```bash
python tools/selfcheck.py
```

Test pracuje w katalogu tymczasowym: tworzy kandydata, odrzuca niekompletny
wpis, rejestruje kompletny, uruchamia jego kod, eksportuje ZIP i sprawdza
odrzucenie ścieżki wychodzącej poza projekt. To kontrola narzędzi pakowania,
nie dodatkowy eksperyment naukowy.

Tryb `auto` wybiera pierwszą kontrolę `smoke`, a przy jej braku pierwszy
zadeklarowany punkt wejścia. Dostępne tryby sprawdzisz przez `--list`. Jawne
`--mode smoke` lub `--mode reproduce` wymagają odpowiedniego wpisu w projekcie.
