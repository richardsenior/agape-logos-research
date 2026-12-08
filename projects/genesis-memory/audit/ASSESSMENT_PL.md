# Ocena naukowa: Genesis

## Co zachowujemy

Dokładną, skończoną klasyfikację pamięci kolejności i model wspólnego rejestru, w którym można przeprowadzać interwencje. To dwa konkretne, testowalne wkłady metodologiczne. Nie traktujemy podobieństw do cząstek jako wyniku tej paczki.

W enumeracji dwie widoczne współrzędne binarne tworzą V=C2×C2, a trzecia jest centralnym bitem pamięci. Reguła rozszerzenia ma postać `(x,z)*(y,w)=(x+y,z+w+omega(x,y))`. Po normalizacji pozostaje 512 tablic omega. Warunek łączności akceptuje 16, z czego 8 jest nieprzemiennych. Sześć reguł o minimalnym koszcie czterech zapisów na 16 uporządkowanych par należy do klasy D4 rzędu 8. Q8 jest droższe w tej konkretnej metryce kosztu. To dokładny wynik warunkowy i rozpoznanie znanych struktur grupowych.

Wspólny rejestr pozwala sprawdzić, czy efekt rzeczywiście przechodzi przez stan pośredni: cięcie go usuwa, transplantacja odtwarza, a kierunek przeciwny ma określone opóźnienie. Dokładna mapa ma T^6=I; kompletna pętla nie gromadzi tu nieograniczonej nowej pamięci. Źródłowy protokół bada także rozszczepienie rejestru i wrażliwość na parametry.

## Co odtwarza bieżąca paczka

`python run_checks.py` ponownie enumeruje wszystkie 512 reguł oraz uruchamia niezależne obliczenia symboliczne i 625 całkowitoliczbowych stanów układu wspólnego. Wyniki trafiają do `verification/`. Pełna historyczna kampania numeryczna pozostaje w `source/shared/results/`; można ją uruchomić z katalogu `source/shared` komendą `python run_shared_response.py`.

## Ograniczenia i decyzja

Binarność, centralność pamięci, normalizacja, łączność i koszt zapisu są wejściem. Nie wykazano, że fizyka wymusza właśnie te aksjomaty. Stabilność rodziny parametrów wymaga określonej relacji współczynników i nie jest dowodem samodostrajania. Wartość naukowa leży w jawnej klasyfikacji i rozstrzygających interwencjach. Następny etap powinien poszerzyć klasę reguł i metrykę kosztu, zachowując protokół przed oglądaniem wyniku.

Dowody obliczeniowe: `audit/classify_binary_genesis.py`, `source/shared/validate_exact.py`, `verification/latest.json`. Źródła i integralność kopii: `../PROVENANCE.json`.
