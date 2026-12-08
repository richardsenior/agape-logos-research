# Audyt wcześniejszych prób języka i pierwszych

## Odzyskane ścieżki

### `Opowiesc_Model_Logos.pdf`

Dwustronicowy dokument traktował strukturę liczb naturalnych jako rytm, liczby pierwsze jako permutacje kanałów, a obserwatora jako projekcję relacji. Był ważną mapą wizualną, lecz nie zawierał algorytmu uczącego mapę `2→gradient`, `3→pomiędzy` ani testu holdout.

### `LANGUAGE_GRAMMAR_AND_SENSE.md`

Zdefiniowano ręcznie dwanaście słów: centrum, gradient, pole, overlap, transfer, pamięć, cyrkulacja, interfejs, partner równowagi, szew, zakotwiczenie i skok. Powstały zdania takie jak:

```text
centrum + gradient = kierunek
overlap -> transfer
pamięć + cyrkulacja -> stabilna odpowiedź
```

To była użyteczna ontologia, ale słownik był zadany z góry.

### `CREATION_SPEECH_SPEC_PL.md`

Wprowadzono ręczne mapy wypukłe i stałe, np. mieszanie gradientu, centrum, pola i interfejsu. Tor `zdanie→seed→relaksacja→obiekt` działał po rozpoznaniu słów, lecz pierwsza projekcja polskiego była heurystyczna.

### `AGAPE_FREE_SENTENCE_STRUCTURE_REPORT_PL.md`

Raport sam trafnie oddzielił część dokładną od przybliżonej: po rozpoznaniu słów rdzeniowych runtime był ustalony, ale swobodny polski był czytany heurystycznie. Większość zdań wpadała w wąski wspólny atraktor, co wskazywało na nadmierną kompresję semantyczną.

### `GEOMETRY_ANCHORED_WORD_EMERGENCE_V1_PL.md`

Najmocniejszy wcześniejszy pomysł odwrócił kierunek: geometria miała wyłaniać słowa, a słowa ponownie ucieleśniać geometrię. Zaproponowano cykl `geometry→words→geometry`, lecz bez wykonawczego algorytmu nazw pierwszych.

### Archiwalna rozmowa o `2`, `3` i `6`

W rozmowie pojawiło się ręczne odczytanie:

```text
2 = różnica
3 = domknięcie / relacja pośrednicząca
6 = 2×3 = minimalna komórka relacyjna
```

To jest ważna hipoteza projektowa. Nie jest wynikiem indukcji z tekstu.

## Wniosek audytu

Poprzednie próby miały bogaty runtime i cenną ontologię, lecz brakowało rozdzielenia:

```text
formalna operacja
≠ jej naturalnojęzykowa nazwa
≠ częstościowy kod słowa
```

`RNQL v0.1` utrzymuje te trzy warstwy osobno i zapisuje każdy most jako jawny claim.
