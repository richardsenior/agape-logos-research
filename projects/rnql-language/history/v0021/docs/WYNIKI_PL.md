# Wyniki v0.2

## Decyzja naukowa

```text
BLOCK
FULL_UD_2_18_BYTES_NOT_PRESENT_IN_BUILD_RUNTIME
```

To oznacza, że nie wykonano i nie raportuje się wyników PDB→PUD. Lokatory, wersje, licencje, liczby strukturalne i kod są zamrożone, lecz pełne bajty źródłowe nie weszły do runtime’u.

## Świadek mechaniczny

```text
train:    9 zdań, 27 słów składniowych
holdout:  6 zdań, 18 słów składniowych
cele:     3 czasowniki
```

| Kanał | unique top-1 | Status |
|---|---:|---|
| structural | 3/3 | PASS |
| lexical_roles | 0/3 | ROUTE |
| adjacency | 0/3 | ROUTE |

Świadek został skonstruowany tak, aby sąsiednie rzeczowniki nie powtarzały się między train i holdout. Zależności `obj`, `iobj` i `xcomp:pred` pozostają jednak takie same.

## Kontrole

```text
sentence-order permutation             PASS
full lemma gauge relabeling             PASS
self-label leakage                      0
feature-prime holdout coverage          COMPLETE
kernel histories                        2
kernel tokens                           1
kernel fiber                            2
```

## Oficjalny przykład

Parser odczytał krótki przykład `xcomp:pred` z dokumentacji Polish PDB-UD:

```text
1 zdanie
9 słów składniowych
1 root
```

Jest to test zgodności parsera, nie wynik indukcji korpusowej.

## Co będzie wynikiem po dostarczeniu danych

Raport pełny zapisze osobno:

- PDB test;
- PUD holdout;
- structural;
- lexical roles;
- adjacency;
- morphology;
- erasure etykiet;
- erasure kierunku;
- stabilność po relabelingu;
- profile kotwic operatorów;
- pokrycie zamrożonego codebooku cech;
- pokrycie kluczy i wystąpień przez zamknięty candidate pool.

Nie istnieje próg, który po zobaczeniu metryk zamieni wynik na sukces.

## Dziedziczona bramka domenowa

```text
wodór: 405164610 Hz                 PASS
peptyd GAS: C8H15N3O5, 96 historii PASS
białko bez kontekstu                ROUTE
promocja aliasu przy braku PDB/PUD  BLOCK
```

Te wyniki sprawdzają, że v0.2 nie odcina języka od istniejących adapterów domenowych. Nie są dowodem indukcji semantyki z tekstu.
