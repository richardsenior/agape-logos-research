# RNQL - język pytań i kontrola znaczenia

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Obiecujący prototyp kontrolowanego języka i zasad odmowy; nie ma jeszcze pozytywnego wyniku indukcji nowych znaczeń.

## Wartość naukowa

Wartość polega na sprawdzalnej ścieżce od zapisu zdania do typu, kontekstu i wykonania. Mechanizm odmowy jest lepiej określony niż luźne utożsamianie podobieństwa profili ze znaczeniem. Jednocześnie brak zatwierdzonych aliasów jest wynikiem ujemnym dla aktualnego programu indukcji semantyki. Projekt warto rozwijać w jednej wąskiej rodzinie zadań, w której można obiektywnie ocenić wykonanie i uzasadnioną odmowę.

## Podstawa oceny

Ponownie wykonana bramka 12 kandydatów daje 0 PASS / 7 ROUTE / 5 BLOCK. Angielski przykład przechodzi round-trip i wykonanie. Publiczna demonstracja polska z sześcioma syntetycznymi zdaniami działa. W historycznym PUD sama struktura daje 200/3942 unikalnych top1, a sąsiedztwo 195/3942; na PDB struktura przegrywa 403/6463 do 452/6463.

## Ograniczenia

Role składniowe są wcześniej anotowane, a słownik jest zamknięty. Bramka korzysta z zamrożonych świadectw, nie z nowego zewnętrznego korpusu. Kod pierwszych jest adresem cech. Pełnych korpusów UD i prywatnego korpusu rozmów nie uruchamiano; prywatnego korpusu nie ma w publicznym zestawie.

## Następny test

Zamrozić jedną rodzinę operacji i przygotować nowe zdania z wieloznacznością oraz brakiem kontekstu. Porównać trafność wykonania i odmowy z mocnym baseline leksykalnym, bez używania testu do awansu reguł.

## Ponownie wykonane kontrole

- `python reproduce.py` — PASS odtwarzalności: 12 kandydatów, 0 PASS / 7 ROUTE / 5 BLOCK; kontrolowany angielski round-trip i wykonanie.
- `python examples/native_public_demo.py` — Publiczny konstruktor działa na sześciu zdaniach syntetycznych; trzy wyświetlone zapytania demonstracyjne mają PASS.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wyniki pełnych korpusów UD 2.18 pochodzą z archiwum, nie z nowego biegu. Prywatny korpus nie jest częścią wydania.

## Materiały źródłowe

- [projects/rnql-language/README.md](README.md)
- [projects/rnql-language/reproduce.py](reproduce.py)
- [projects/rnql-language/source/v003/src/rnql_grounded_operator_induction/gate.py](source/v003/src/rnql_grounded_operator_induction/gate.py)
- [projects/rnql-language/examples/native_public_demo.py](examples/native_public_demo.py)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
