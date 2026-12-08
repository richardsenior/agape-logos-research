# Czy model radzi sobie już z prawdziwym sygnałem?

## Werdykt

\[
\boxed{\text{jeszcze nie zostało to wykazane}}
\]

Syntetyczna bramka przechodzi. Parser potrafi również wczytać ciągły plik WAV z archiwum projektu i znajduje w nim lokalne maksima energii, powtarzające się słowa krzywizny oraz miejsca wymagające predykcyjnego rozszczepienia. Ten plik jest jednak wygenerowaną sonifikacją projektu, nie niezależnym pomiarem przyrody.

Wynik diagnostyczny WAV:

```text
sample rate                  44100 Hz
kanały                       1
próbki                       74088
local-zero candidates        338
repeated curvature words     30
predictive split candidates  12
status                       ROUTE
```

`ROUTE` jest celowy: bez znanych działań, drugiego obserwatora, ground truth i holdoutu nie można stwierdzić, że znalezione wzory są rzeczywistymi generatorami, a nie cechami renderera audio.

## Dlaczego realny sygnał jest trudniejszy

W rzeczywistym pomiarze zwykle nie znamy jednocześnie:

- właściwej skali czasu;
- liczby źródeł;
- dryfu sensora;
- granicy pomiędzy szumem a zmianą świata;
- tego, czy return jest topologiczny, fazowy czy tylko przybliżony;
- tego, które zdarzenia są działaniami obserwatora;
- tego, czy jedna klasa relacji ma kilka stanów predykcyjnych;
- tego, czy proces jest stacjonarny.

W v0.9 część tych elementów jest uczona, ale kilka nadal należy do zaprojektowanego świata: trzy rodziny krzywizny, ścisły nuisance gap, skończony atlas, przemienne generatory i observer chart rzędu najwyżej 2.

## Następny test mierzony

Dobrym pierwszym benchmarkiem jest source-locked, wielokanałowy sygnał fizjologiczny z niezależnymi anotacjami. Protokół powinien wyglądać tak:

```text
rekordy treningowe jednych osób
→ uczenie lokalnych zer, nuisance i włókien
→ zamrożenie modelu i fingerprint
→ rekordy holdout innych osób
→ odślepienie anotacji zdarzeń
```

Wymagane kontrole:

- phase randomization;
- time reversal;
- block shuffle zachowujący widmo amplitud;
- jeden kanał kontra kilka kanałów;
- proste baseline'y detekcji pików i autokorelacji;
- leave-subject-out;
- calibration-free transfer;
- raportowanie `PASS/ROUTE/BLOCK`, a nie progu dobranego po wyniku.

Pakiet zawiera locator-lock do MIT-BIH i jawny `BLOCK`, ponieważ surowe bajty rekordu nie zostały dołączone do tego wydania. To jest granica dowodowa, nie problem technicznego marketingu.
