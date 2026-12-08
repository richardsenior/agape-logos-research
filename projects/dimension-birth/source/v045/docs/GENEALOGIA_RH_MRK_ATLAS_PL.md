# Genealogia RH / MRK / atlas

Ta genealogia wyjaśnia pochodzenie konstrukcji. Nie przenosi żadnego twierdzenia RH, fizycznego, biologicznego ani klinicznego.

## Rodzic wykonawczy

Dokładny kod `RelationalStereoCordon v0.4.4-dev` jest osadzony w:

```text
parents/relational_stereo_cordon.py
```

V0.4.5 używa z rodzica:

- poprzecznych portów zerowych;
- komórek samej orientacji;
- lokalnego przesunięcia stereoskopowego;
- zamkniętej trajektorii;
- profilu stycznej/krzywizny;
- kontroli domknięcia i równowagi twarzy.

## Pamięć jako skala

Z `RH_ATOM_06_MEMORY_AS_SCALE_REPORT.md` pochodzi zasada, że pamięć nie musi rosnąć jako payload punktu. Może istnieć jako zgodny transport tej samej relacji pomiędzy skalami. W v0.4.5 pamięcią wyższego poziomu jest uporządkowany residual kolejnych komórek.

## Relacja integralna i kompozycja

`RH_ATOM_07_INTEGRAL_COMPOSITE_REPORT.md` dostarcza genealogii kompozycji: obiekt wyższego poziomu ma wynikać z legalnego składania relacji niższych, nie z arbitralnej etykiety. Dlatego harmoniczne i mieszane częstości pozostają dziećmi kraty.

## Atlas i szwy

Z gałęzi K_RUBIK 69–70 i K121 pochodzą zasady:

- lokalna karta nie daje automatycznie globalnego claimu;
- karty muszą być łączone przez jawne przejścia;
- konieczny jest ledger niespójności i niewyczerpanych okien;
- nie wolno zastępować atlasu jednym globalnym skrótem.

W v0.4.5 odpowiadają im transport, cocycle, holdout i `ROUTE`.

## MRK

Kod `mrk_hp_field_v0_35_optimized.py` jest genealogią idei, że nowy kierunek może być kolektywną relacją wielu niższych stopni swobody. V0.4.5 nie importuje ani nie uruchamia MRK. Przejmuje tylko ograniczenie konstrukcyjne:

> nowy wymiar musi zwiększać rangę po legalnej redukcji i powrocie, a nie tylko poprawiać dopasowanie.

## BBP / FIBO / DNA

Historyczne źródła kordonu i DNA są przechowywane jako genealogia. Nie są regułą wykonawczą v0.4.5. Zachowana została jedynie ogólna zasada:

```text
payload relacji
+ granica zapisu
+ granica odczytu
+ kontrola readbacku
```

Obecne certyfikaty używają SHA-256 wyłącznie do integralności. Nie kodują biologicznego DNA i nie implementują BBP ani Fibonacciego.

## Rejestr źródeł

Dokładne ścieżki, role, rozmiary i SHA-256 znajdują się w:

```text
SOURCE_GENEALOGY.json
```

Test `tests/test_source_genealogy.py` ponownie oblicza wszystkie hashe.
