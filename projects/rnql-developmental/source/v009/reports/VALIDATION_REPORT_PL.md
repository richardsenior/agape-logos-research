# Raport walidacji v0.9

```text
testy źródła                           69/69 PASS
python compileall                       PASS
regeneracja raportu                     BYTE_IDENTICAL
synthetic scientific gate              PASS
real measured signal claim             BLOCK
parent kernel byte identity             9/9 PASS
source lock files                       52
protocol seal files                     21
runtime dependencies                    0
normative float literals                0
wheel build A == wheel build B          BYTE_IDENTICAL
repo report == installed wheel report   BYTE_IDENTICAL
final ZIP manifest                      PASS
testy po rozpakowaniu ZIP               69/69 PASS
```

## Wynik syntetyczny

- 181 relacyjnych local-zero cells, wszystkie z dodatnim marginesem;
- brak wspólnego przestrzennego punktu spoczynku;
- 54/60 stanów w treningu;
- autonomiczny split jednego włókna na return 3 i 12;
- 71/71 przejść holdout;
- 6/6 niewidzianych centrów;
- 8/8 wariantów kontekstowych.

## Warunek uruchomienia wheel

Kod zainstalowany z wheel odtwarza raport bajtowo, gdy `--root` wskazuje katalog zawierający source-locked plik diagnostyczny:

```text
sources/signal_probe/project_growth_proto_zeta_relax.wav
```

Plik ten jest częścią pełnego wydania ZIP, a nie samodzielnego wheel.

## Granica

`PASS` dotyczy skończonego świata syntetycznego. Diagnostyka WAV ma `ROUTE`, a claim mierzonych danych ma `BLOCK`, ponieważ bajty realnego sygnału nie weszły do source locku.

## Hashes

```text
wheel SHA-256: f0f5ac14b6667932de077b29a285dfe459403a0bcd360a683292868ad0cdea5e
results SHA-256: 4c9a17e84f91a0e74268082ed8a2a476a7bb4ba7278537d20c6099e92530a5b7
source-lock SHA-256: 8f343e2278b3c6aed84b2330a6f58d5bd8fe6baa9140d268bb75ad5bb394f1fd
protocol-seal SHA-256: 4c98bae431bd08be9a0b5a70e322b74e03bc4fbaae16f3e06b15472d22e5185b
parent-kernel-lock SHA-256: f404053d3db569752e3487847167490f06da259baf26b3773c97356396dcb995
```
