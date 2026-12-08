# Kod i struktura

## `conllu.py`

Ścisły parser dziesięciu kolumn CoNLL-U. Pomija rekordy multi-word token i empty node w podstawowym drzewie, ale nie zmienia słów składniowych. Waliduje identyfikatory, głowy i dokładnie jeden root.

## `profiles.py`

Buduje cztery kanały zliczeń. `ProfilePolicy` umożliwia zamrożone ablacje: etykiety pełne, bazowe lub usunięte; kierunek i odległość włączone albo usunięte; ścieżki dwukrokowe włączone albo usunięte.

## `retrieval.py`

Normalizuje histogramy dokładnymi ułamkami i liczy przecięcie. Ranking nie rozcina remisów. Candidate pool jest przecięciem kluczy treningu i zapytania z tym samym UPOS.

## `anchors.py`

Ładuje sześć formalnych operatorów rodzica i polskie kotwice. Agreguje profile kotwic i porównuje aliasy. Celowo nigdy nie zwraca semantycznego `PASS` na podstawie podobieństwa.

## `grounding.py`

Odtwarza trzy niezmienione zobowiązania rodzica: relację częstotliwości wodoru, kompozycję peptydu GAS i nierozstrzygnięte pytanie o strukturę białka. Implementuje bramkę, która zabrania promocji aliasu na podstawie samego profilu korpusowego.

## `factorization.py`

Tworzy kanoniczny codebook cech treningowych. Sortowanie jest po pełnym identyfikatorze cechy, nie po częstości. Nieznane cechy holdoutu pozostają `unresolved`.

## `gauge.py`

Globalnie zmienia nazwy lematów bez zmiany grafów. Służy do sprawdzenia, czy metryka nie korzysta z powierzchniowych nazw celu.

## `sources.py`

Przechowuje przypięte tagi i lokalizatory UD 2.18. Downloader zapisuje do pliku tymczasowego, przenosi atomowo, uruchamia parser, sprawdza liczby strukturalne i tworzy lokalny manifest SHA-256. `run` ponownie sprawdza zarówno strukturalne zobowiązania, jak i byte-lock; dla plików dostarczonych ręcznie służy komenda `lock`.

## `experiment.py`

Realizuje zamrożony plan. Bez pełnego preflightu nie tworzy metryk naukowych. Zawiera także jawnie oznaczony syntetyczny witness i parser oficjalnego przykładu PDB.

## `kernel_bridge.py`

Korzysta z bajtowo niezmienionego `RELATIONAL_KERNEL`. Kolejność ingestii jest ukryta w readbacku tokenu, ale pozostaje w imprincie i we włóknie dekompilatora.

## `cli.py`

Udostępnia `fetch`, `preflight`, `lock`, `run`, `compare`, `profile`, `anchors`, `synthetic` i `release-report`.


## Moduły dodane w v0.2.1

```text
artifacts.py   deterministyczny i atomowy eksport codebooku, profili i diagnostyki
legacy.py      klasyfikacja zgłoszeń z zablokowanego biegu v0.2
```

`profiles.audit_target_leakage` nie szuka już podciągu. Korzysta z parsera pełnego pola lematu. CLI `run` domyślnie tworzy katalog `<output_stem>_artifacts`; `audit-v02-report` audytuje poprzedni raport bez obliczania metryk.
