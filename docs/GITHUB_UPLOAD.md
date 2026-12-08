# Publikacja na GitHub i stronie / GitHub and website

## PL - cała kolekcja

Rozpakuj główny ZIP. Repozytorium stanowi zawartość katalogu
`agape-logos-research/`. Katalog `individual-packages/` zawiera alternatywne
samodzielne paczki, po jednej na projekt. Nie dodawaj głównego ZIP jako pliku
źródłowego do repozytorium.

Utwórz puste repozytorium na swoim koncie GitHub, bez dodawania drugiego
README ani licencji. W rozpakowanym katalogu kolekcji wykonaj:

```bash
git init -b main
git config user.name "Agape Logos"
# Wstaw własny adres noreply z ustawień GitHub, bez publikowania prywatnego adresu.
git config user.email "TWOJ_ADRES_NOREPLY_Z_GITHUB"
python tools/validate_repository.py
python tools/catalog.py --check
git add .
git commit -m "Publish Agape Logos research collection 2026.12.08"
git remote add origin https://github.com/TWOJ_LOGIN/agape-logos-research.git
git push -u origin main
```

`TWOJ_LOGIN` i `TWOJ_ADRES_NOREPLY_Z_GITHUB` to pola do zastąpienia. Konfiguracja
autora dotyczy tylko tego repozytorium. Samo usunięcie nazwiska z dokumentów
nie zmienia danych autora w przyszłych commitach; powyższe ustawienie pozwala
używać publicznej nazwy Agape Logos.

Możesz również użyć GitHub Desktop. Przy większej liczbie plików wygodniej
przekazać cały katalog przez Git niż przez przeglądarkę.

## PL - osobny projekt

Rozpakuj `individual-packages/<id>.zip`. Projekt ma własny LICENSE AGPL,
README_PL/README.md, README_EN, źródła, zależności, dane o pochodzeniu i ocenę.
Uruchom komendę z jego README. Dla measured-dynamics najpierw użyj importera
Silverbox. Następnie utwórz osobne repozytorium analogicznie jak wyżej.

## PL - strona agapelogos.pl

Folder `website/` zawiera opisy PL/EN jako Markdown, JSON i dwie kompletne
strony HTML. Do CMS wklej odpowiednie opisy; HTML można umieścić jako gotowe
podstrony, zachowując obie wersje w tym samym katalogu. Szczegóły znajdują się
w `website/README.md`. Ocena naukowa jest oddzielnym PDF i plikiem Markdown.

## EN

Extract the main archive. Use the contents of `agape-logos-research/` as one
repository, or extract an individual project ZIP for a separate repository.
Each includes the full AGPL license, bilingual documentation and provenance.

Create an empty GitHub repository and run the commands above after replacing
the account and noreply email placeholders. Set the repository-local author
name to `Agape Logos` if you want that public attribution in future commits.
Removing a name from documents does not change Git commit metadata.

Use `website/` for the existing website: Markdown for a CMS, JSON for imports,
or the two standalone HTML pages kept in one directory. The scientific
assessment is a separate document. Measured Dynamics needs a local Silverbox
import; the publication exporter excludes those data even after import.

## Kontrole i limity / Checks and limits

GitHub Actions checks repository structure and catalogue consistency. The
manually triggered project workflow executes the selected command. Missing
external data must be provided in a suitable local environment; a structural
PASS is not a scientific result. Local checks included here are not a claim
that GitHub Actions has already run on your account.

According to the official documentation checked on 2026-12-08, browser upload
allows 100 files at a time and 25 MiB per file; regular Git blocks files larger
than 100 MiB. The unpacked repository has been checked against file sizes.

- [GitHub: adding a file](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [GitHub: large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- [GitHub: importing local code](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)
