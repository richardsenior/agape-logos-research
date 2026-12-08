# RelationalDimensionBirthAtlas v0.4.5-dev

## Cel

Ten prototyp sprawdza, czy uporządkowany residual pomiędzy kolejnymi komórkami `zero→zero→zero` jest tylko szumem lub harmoniczną istniejącej relacji, czy tworzy własny, transportowalny kordon i uzasadnia narodziny nowego wymiaru atlasu.

Model nie dodaje współrzędnej dlatego, że większy model lepiej dopasowuje dane. Nowy wymiar pojawia się wyłącznie wtedy, gdy residual:

1. tworzy dwie niezapadnięte twarze;
2. ma stabilną częstość na komórkę wybraną tylko na discovery;
3. przenosi się na holdout bez zmiany modelu;
4. przewyższa permutacyjne nulle niszczące kolejność;
5. przechodzi transport jednego kroku i test cocycle dwóch kroków;
6. ma niepomijalną energię;
7. nie należy do ograniczonej kraty całkowitoliczbowej już odkrytych częstości.

## Obraz konstrukcji

```text
jedna obserwacja lub kilka obserwacji
→ porty zerowe nośnika
→ lokalne kordony stereoskopowe v0.4.4
→ wspólna rodzina pozioma
→ residual pomiędzy kolejnymi komórkami
→ kandydat na kordon pionowy
→ transport + holdout + null porządku
→ krata harmonicznych i dzieci mieszanych
→ niezależny moduł albo ROUTE
→ atlas wielu kordonów
```

Wymiar raportowany przez probe jest równy:

```text
1 + liczba niezależnych kordonów pionowych
```

Pierwszy wymiar to bazowy cykl `zero→zero→zero`. Harmoniczne i częstości mieszane są dziećmi istniejących kordonów i nie zwiększają rangi.

## Stan

```text
SOFTWARE VALIDATION                 PASS
UNIT TESTS                          PASS — 15/15
INDEPENDENT MATHEMATICAL AUDIT      PASS — 10/10
FROZEN SYNTHETIC WITNESS            PASS — 23/23
EXTENDED SYNTHETIC STRESS           PASS — 17/17 oczekiwanych zachowań
SYNTHETIC DIMENSION BIRTH           PASS — ograniczone światy syntetyczne
FOUR-PHASE SCALAR RECOVERY          ROUTE — znana granica
REAL SIGNAL                         NOT RUN
SEMANTIC TOKEN                      NOT DEFINED
PHYSICAL / DNA / QUANTUM / RH CLAIM BLOCK
CLINICAL CLAIM                      BLOCK
```

## Uruchomienie

Wymagany jest CPython `>=3.11`; pakiet korzysta wyłącznie z biblioteki standardowej.

Szybka, pełna kontrola kodu i zamrożonych dowodów:

```powershell
& $PYTHON_3146 .\RUN_ALL.py
```

Ponowne obliczenie wszystkich ciężkich światów i stress-case'ów:

```powershell
& $PYTHON_3146 .\RUN_ALL.py --deep
```

`--deep` może potrwać kilka minut. Każdy ciężki świat jest wykonywany w osobnym procesie, aby wynik nie zależał od stanu interpretera po poprzednich eksperymentach.

Wyniki pojawią się w:

```text
run_output/RUN_SUMMARY.json
run_output/PRIMARY_RESULT.txt
run_output/RELATIONAL_DIMENSION_BIRTH_ATLAS_v0_4_5_dev_REVIEW.zip
```

## Najważniejsze wyniki

- Jedna faza i dowolna liczba jej harmonicznych pozostają jednowymiarowe.
- `sin(t)+0.1 sin(√2 t+0.3)` tworzy dokładnie jeden niezależny kordon pionowy o częstości około `√2−1` cyklu na komórkę.
- Druga harmoniczna tego kordonu jest wykrywana jako dziecko kraty, a nie nowy wymiar.
- Trzy niewspółmierne fazy w jednej funkcji tworzą dwa niezależne kordony i atlas wymiaru 3.
- Dwie obserwacje tej samej fazy nie zwiększają wymiaru.
- Dwie i trzy niezależne obserwacje zwiększają rangę odpowiednio o 1 i 2.
- Chirp, szum bez porządku, brak zer i zbyt krótka obserwacja otrzymują `ROUTE`, zamiast sztucznego wymiaru.
- Cztery fazy zmieszane w jednej funkcji pozostają obecnie `ROUTE`; probe nie maskuje tej granicy.

## Granice interpretacji

`PASS` oznacza wykonawczy, syntetyczny świadek mechanizmu. Nie oznacza odkrycia wymiaru fizycznego, biologicznego ani klinicznego. Częstość pionowa jest relacją między kolejnymi komórkami, nie częstotliwością w hercach. SHA-256 jest adresem integralności certyfikatu, nie przestrzenią podobieństwa i nie semantycznym tokenem.

Szczegóły:

- `docs/MATEMATYCZNY_RDZEN_PL.md`
- `docs/DIMENSION_BIRTH_I_MULTI_CORDON_ATLAS_PL.md`
- `docs/MINIMALNY_ALGORYTM_PL.md`
- `docs/TESTY_I_GRANICE_PL.md`
- `docs/GENEALOGIA_RH_MRK_ATLAS_PL.md`
- `CLAIM_LEDGER.md`
- `VALIDATION_REPORT_PL.md`
