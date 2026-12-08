# Wydanie 2026-12-08 / Release 2026-12-08

## PL

- Ponowna ocena wszystkich 16 projektów: osobny PDF, Markdown i rejestr JSON.
- Opisy każdego projektu po polsku i angielsku, około 200 słów na język;
  README w obu językach, zbiorcze materiały Markdown/JSON/HTML na stronę.
- Pełny AGPL-3.0-or-later w katalogu głównym i każdej samodzielnej paczce.
  Zachowane wcześniejsze MIT oraz odrębne warunki danych, dokumentacji i Psi4.
- Publiczna atrybucja Agape Logos, https://www.agapelogos.pl, również w CFF.
  Zmiany atrybucji obejmują rekurencyjnie zagnieżdżone archiwa do głębokości 15.
- Ponowne ukierunkowane kontrole wszystkich 16 projektów, ze wskazaniem
  faktycznego zakresu, starych dat protokołu, znanych błędów i wyników ujemnych.
- Wyłączenie 17 plików z pomiarami Silverbox z publicznej dystrybucji; lokalny
  importer ze sprawdzeniem SHA-256 i zachowaniem historycznych ogonów prognoz.
- Aktualizacja szablonu nowych prac, katalogu EN, eksportu i informacji o GitHub.

Rdzenie modeli naukowych pozostają bajtowo niezmienione. Modyfikacje dotyczą
warstwy wydawniczej, atrybucji i importu danych. W measured-dynamics zmieniony
runner jawnie sprawdza obecność wejść i porównuje prognozę po inicjalizacji.
W QED zmienione bajty historycznego ZIP zmieniają jego skrót oraz ewentualne
świadectwo środowiska oparte na tym skrócie; nie zmieniają algebry ani kwadratury.

Historyczne manifesty w źródłach opisują poprzednie wersje. Bieżące
PROVENANCE.json i CHECKSUMS.sha256 opisują obecną publikację. Nie należy
porównywać nowego ZIP do starego skrótu i interpretować tego jako zmiany modelu.

## EN

This release adds a separate reassessment, bilingual project descriptions,
full AGPL notices, public Agape Logos attribution and website-ready content.
Specified checks were rerun for all 16 projects, including known failures.
Historical license grants and third-party terms are retained.

Seventeen measurement-bearing Silverbox files are omitted from public
distribution. A local hash-checked importer restores the exact inputs while
retaining independent historical prediction tails. Export excludes those
inputs even after a local import.

Scientific model cores remain byte-identical. Publication wrappers, metadata
and attribution are updated. Changed bytes in QED ancestry archives alter
their hashes and hash-based provenance witnesses, not the numerical model.
Historical manifests describe older snapshots; current provenance and
checksums describe this release.
