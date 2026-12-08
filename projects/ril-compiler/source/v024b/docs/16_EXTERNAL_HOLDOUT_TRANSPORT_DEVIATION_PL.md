# Odchylenie transportowe zewnętrznego holdoutu PDB

## Status

```text
NOT_EXECUTED__EXCLUDED_FROM_GATE_AND_MECHANISM_VERDICT
```

Przed analizą współrzędnych zapieczętowano pomocniczy wariant protokołu obejmujący dwie publiczne struktury PDB: `4HHB` i `1AKE`. Wariant ten miał być dodatkową, współrzędnościowo odseparowaną replikacją operatora działającego na akcjach ścieżki.

Po zamrożeniu protokołu:

- plik `4HHB.cif` został poprawnie zapisany;
- środowiskowy filtr transportu nie pozwolił utrwalić pliku współrzędnych `1AKE` w wymaganym formacie MIME;
- protokół wymagał obu wpisów, dlatego nie wykonano częściowej analizy tylko na `4HHB`;
- nie zmieniono listy wpisów, metryki, operatora ani progu;
- całą próbę oznaczono jako niewykonaną i wyłączono z bramki.

## Integralność śladu

| Pozycja | Wartość |
|---|---|
| `4HHB.cif` | 740108 bajtów |
| SHA‑256 `4HHB.cif` | `13b391be76011903cb96f001f3209db6566be2191362076a08cb2e01e8fa68f2` |
| `1AKE` | brak lokalnego pliku współrzędnych |
| Wpływ na wynik v0.24B | żaden |

Pliki prerejestracji i pieczęci pozostawiono w `docs/archived_protocol_attempt/`. Są śladem historii metodologicznej, a nie dowodem empirycznym.

## Dlaczego nie wykonano testu częściowego

Uruchomienie tylko na `4HHB` po ujawnieniu problemu transportowego zmieniłoby zamrożoną populację holdoutu. Taki wynik nie spełniałby pierwotnego kontraktu i stwarzałby możliwość selekcji po fakcie. Właściwą decyzją było zachowanie protokołu oraz jawne oznaczenie próby jako `NOT_EXECUTED`.

## Źródła publiczne

- RCSB PDB entry: `https://www.rcsb.org/structure/4HHB`
- RCSB PDB entry: `https://www.rcsb.org/structure/1AKE`
- RCSB file download services: `https://www.rcsb.org/docs/programmatic-access/file-download-services`
