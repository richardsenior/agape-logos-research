# Raport walidacji RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0.8

## Decyzja

`PASS` dla syntetycznego świadka mechanizmu.

Nie jest to prerejestrowany eksperyment naukowy. `PROTOCOL_SEAL.json` jest uczciwie oznaczony jako:

`POST_IMPLEMENTATION_INTEGRITY_SEAL_NOT_A_PREREGISTRATION`.

## Wynik wykonawczy

| Bramka | Wynik |
|---|---:|
| próbki treningowe | 44 798 |
| epizody ruchu | 3 125 |
| klasy śladu ruchu | 5 |
| stany ilorazowe | 625 |
| identity z efektu | PASS |
| generatory bezpośrednie | 2 |
| P5 = [P2,P3] | niezerowy |
| P7 = [P2,P5] | niezerowy |
| postać normalna | 625/625 |
| klasyfikacja epizodów holdoutu | 432/432 |
| końce słów holdoutu | 54/54 |
| AB różne od BA | 625/625 stanów |

## Testy i integralność

| Kontrola | Wynik |
|---|---:|
| testy repozytorium | 86/86 PASS |
| kompilacja Python | PASS |
| kernel rodzica | 9/9 BYTE MATCH |
| raport repozytorium vs zainstalowany wheel | IDENTICAL |
| wheel build A vs build B | BYTE IDENTICAL |
| zależności runtime | 0 |
| literały float w kodzie normatywnym | 0 |

## Hashe przed finalnym ZIP-em

`parent v0.7 SHA-256: 2ee8b964b99a16e84abf160f98edf5d8a1d6b9ced23d57413f0c8cecd0c33f0b`

`wheel SHA-256: f6d4a7758dcea3e84ab0c4b89e4647efdee9a94791eb890cbe775f21e60eedf3`

`results.json SHA-256: 438329122d7f8add00bf39f21f7a9b6273359ba03ce20c3f7d4627af196d5f94`

## Granica claimu

Walidacja pokazuje poprawność jednej skończonej konstrukcji: z nieetykietowanego śladu motorycznego i odczytów świata można odzyskać dwie klasy generatorów, ich odwrotności, identity oraz dwa generatory komutatorowe. Nie pokazuje, że każda rzeczywista relacja tworzy taką samą wieżę, że liczby 5 i 7 są fizycznie wyróżnione ani że model jest biologicznym modelem neuronu.

## Test archiwum wydania

Kandydacki ZIP został rozpakowany do pustego katalogu. Pełny zestaw testów uruchomiony z rozpakowanego źródła zakończył się wynikiem `86/86 PASS`. Po wpisaniu tej informacji zbudowano finalny ZIP i powtórzono tę samą kontrolę.
