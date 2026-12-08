# MRK measured external benchmark and residual-chain certification v0.4

## Minimalne jądro relacji — pierwsza brama na publicznych danych pomiarowych

Wersja v0.4 sprawdza, czy aktywna gramatyka napraw rozwinięta w MRK v0.1–v0.3 przenosi się z układów konstruowanych na dwa publiczne benchmarki pomiarowe:

- **Silverbox** — układ elektroniczny o dynamice zbliżonej do oscylatora Duffinga;
- **Cascaded Tanks** — rzeczywisty układ dwóch zbiorników z nieliniowością miękką i przepełnieniem;
- **Bouc–Wen** — lokalnie wygenerowana, niezależnie zasiana kontrola dodatnia pamięci histeretycznej; nie jest liczona jako drugi benchmark pomiarowy.

## Werdykt

```text
PARTIAL_PASS_MECHANISM_TRANSFER_WITH_EXTERNAL_LIMITATIONS
```

| Układ | Łańcuch wybrany bez testu | Wynik końcowy | Brama |
|---|---|---:|---|
| Silverbox, multisine | `PORT → REFINE → EXTEND` | RMSE 0,379 mV | PASS |
| Silverbox, arrow full | ten sam | RMSE 0,654 mV | PASS |
| Silverbox, arrow bez ekstrapolacji | ten sam | RMSE 0,387 mV | PASS |
| Cascaded Tanks | `PORT → BRANCH → REFINE` | RMSE 0,759 V | **FAIL** względem ablacji 0,621 V |
| Bouc–Wen control | `PORT → CYCLE → EXTEND` | NRMSE 0,299 | PASS względem ablacji 0,803 |

Wynik nie został poprawiony po odczycie testu. Negatywna brama Cascaded Tanks jest częścią wyniku.

## Co dokładnie testowano

Model rozpoczyna od autoregresyjnego `RETURN`, a następnie może dodawać operacje:

- `PORT` — jawny kanał wejścia środowiskowego;
- `REFINE` — głębszy, gładki przekrój tej samej relacji;
- `EXTEND` — większa pojemność pamięci czasowej;
- `BRANCH` — orientowane współrzędne gałęzi dla progów/skrajnych reżimów;
- `CYCLE` — wewnętrzne stany pamięci pętli i orientowane pole cyklu.

Operacja jest przyjmowana tylko wtedy, gdy na zamrożonej walidacji:

1. poprawia free-run NRMSE o co najmniej 2%;
2. wygrywa w co najmniej 2 z 3 okien;
3. dla operacji specjalizowanej przewyższa dopasowaną kontrolę o co najmniej 5%;
4. pozostaje stabilna numerycznie.

## Najważniejszy rezultat naukowy

v0.4 potwierdza, że aktywna gramatyka może wybrać różne, sensowne klasy reprezentacji dla różnych układów. Jednocześnie falsyfikuje mocniejszą tezę, że lokalny podpis walidacyjny wystarcza do stabilnego rozpoznania mechanizmu w nowym środowisku. `BRANCH` był przekonujący na ogonie zbioru uczącego, lecz nie przeniósł się na oficjalny test zbiorników.

## Uczciwa granica interpretacji

- Sukces Silverbox jest sukcesem **procedury wyboru reprezentacji**, lecz wybrana struktura jest w praktyce wielomianowym NARX-em z 12 opóźnieniami. Nie stanowi sama w sobie nowego prawa fizycznego.
- Bouc–Wen jest kontrolą syntetyczną, nie zewnętrznym pomiarem.
- v0.4 identyfikuje residual na poziomie całego układu/rodziny trajektorii, nie etykietuje każdego pojedynczego punktu czasu.
- Typ residualu pozostaje operacyjny względem skończonej biblioteki napraw; nie jest dowodem unikalnej ontologii fizycznej.

## Odtwarzanie

Środowisko referencyjne: Python 3.13, NumPy, SciPy, pandas, scikit-learn, matplotlib.

```bash
python src/benchmark_data.py
python RUN_ONE_DEVELOPMENT.py silverbox
python RUN_ONE_DEVELOPMENT.py cascaded_tanks
python RUN_ONE_DEVELOPMENT.py bouc_wen_control
python COMBINE_DEVELOPMENT.py
python RUN_SEALED_TEST.py
python RUN_POSTHOC_AUDIT.py
python CREATE_REPORT_ASSETS.py
python RUN_GATE.py
```

`RUN_SEALED_TEST.py` odtwarza test z zamrożonego łańcucha. `RUN_POSTHOC_AUDIT.py` jest jawnie eksploracyjny i nie może zmieniać werdyktu.

## Najważniejsze pliki

- `FOUNDATIONS_EXTENSION_MRK_v0_4.md` — formalny fundament;
- `config/frozen_protocol.json` — zamrożony protokół;
- `config/protocol_seal.json` — lokalne zobowiązanie kryptograficzne;
- `results/development_discovery.json` — wybór łańcuchów bez testu;
- `results/sealed_test_summary.json` — werdykt;
- `results/gate_matrix.csv` — macierz bramek;
- `docs/04_ANALIZA_NEGATYWNEJ_BRAMY_CASCADED_TANKS_PL.md` — analiza porażki;
- `results/posthoc/` — audyt po odpieczętowaniu, wyraźnie oddzielony od wyniku głównego.

## Integralność

SHA-256 protokołu po kanonicznej serializacji JSON:

```text
9a461db4972f0227e101186bf23d7f3881ac2090baaee327ebb0d998f0e327ca
```

Seal jest lokalny. Nie był zewnętrznie prerejestrowany ani administrowany przez niezależną osobę. Przed sealem obejrzano opisowe zakresy archiwów w celu kontroli integralności, ale trajektorie testowe nie były używane do dopasowania, wyboru operacji ani progów. Zobowiązanie przedtestowe obejmowało kanoniczny plik protokołu, a nie cały kod źródłowy; kod i komplet wyników są hashowane dopiero w końcowym inwentarzu pakietu.
