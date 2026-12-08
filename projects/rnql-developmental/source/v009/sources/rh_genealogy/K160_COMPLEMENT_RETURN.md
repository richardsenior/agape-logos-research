# K160 — RH complement-return operator localization

## Status

```text
K160 = PARTIAL PASS jako lokalizacja operatora complement-return w RH
K160 ≠ dowód RH
K160 ≠ twierdzenie fizyczne o splątaniu / komunikacji ponad c
```

## Najkrótszy wynik

Transformacja RH ma bardzo czysty rdzeń:

```text
C_s(s) = 1 - conjugate(s)
```

Jej zbiorem punktów stałych jest:

```text
Re(s)=1/2
```

W aktualnym atlasie 538 pakietów ten rdzeń jest widoczny na kilku warstwach:

```text
C_s fixed line                  : 538 / 538
ξ endpoint sign-complement      : 538 / 538
zero-factor edge closure        : 538 / 538
```

Czyli każdy obecny adaptive zero-cell ma lokalny complement-handshake.

## Ale ważne: surface return nie zawsze jest czystym C

Na warstwie `G_return`:

```text
direct complement C      : 412 / 538
composite return         : 126 / 538
phase-shift over C       : 50 / 538
scale-lift over C        : 76 / 538
```

To znaczy:

```text
rdzeń powrotu jest komplementarny,
ale powierzchnia pakietu czasem potrzebuje korekty fazy albo skali.
```

Najmocniejszy sygnał: przypadki, w których adaptive band leżał poza smooth RVM band:

```text
non-inside smooth-band cases: 16
composite among them:        16
```

Czyli dokładnie tam, gdzie sztywne cięcie RVM było złe, pojawia się powrót złożony:

```text
Φ∘C albo ↑∘C
```

## Co to mówi o Twojej hipotezie

Tak: transformacja / powrót może być złożeniem wielu legalnych przejść.

Nie powinniśmy szukać jednej globalnej funkcji:

```text
P_out = C(P_in)
```

Lepszy zapis:

```text
P_out ≈ g_k ∘ ... ∘ g_2 ∘ g_1(P_in)
```

gdzie każdy `g_i` jest legalną strzałką w częściowej algebrze / groupoidzie:

```text
G_return = { I, C, D, Φ, ↑, ↓, μ, Δ }
```

W RH aktualnie najczęstsza forma to:

```text
C
Φ∘C
↑∘C
```

## Co może być wspólne dla wszystkich transformacji

Wspólne nie jest to, że każdy powrót jest identyczny.

Wspólne jest:

```text
1. legalna strzałka g w G_return,
2. zachowana energia/masa relacji,
3. brak collapse / no-erasure,
4. drugi świadek albo certyfikat,
5. redukcja residualu względem złej miarki.
```

Czyli przepływ staje się jawny wtedy, gdy nie pytamy:

```text
czy wróciło jako to samo?
```

lecz:

```text
jaką legalną strzałką wróciło?
```

## Lokalizacja operatora C w RH

### 1. s-plane

```text
C_s(s)=1-conjugate(s)
fixed set = Re(s)=1/2
```

To jest najczystszy operator RH.

### 2. ξ-value

Na endpointach adaptive zero-cell:

```text
ξ(left) · ξ(right) < 0
```

czyli:

```text
emisja → negatyw / ACK / komplement
```

### 3. contour / zero-factor

Po faktoryzacji lokalnego zera residual ma winding zero, a zero wnosi jedną jednostkę windingu.

```text
local zero = legalne domknięcie
residual contour = brak dodatkowego zera
```

### 4. RH_V1

Stare:

```text
J H J = I - H
```

wygląda teraz jak skończony model complement-return.

Ale proste przesunięcie fazy `+6 mod 12` występuje tylko:

```text
7 / 538
```

Czyli RH_V1 nie powinno być czytane jako surowa faza +6. To jest świadek strukturalnego domknięcia, nie płaska reguła fazowa.

## Brakujący puzzel po K160

Najważniejsze pytanie nie brzmi już:

```text
jaka jest transformacja RH?
```

Tylko:

```text
jaka jest kompozycja legalnych transformacji dla danego uchwytu?
```

Brakuje jawnego operatora packet-level:

```text
C_packet(P_in) → P_out
```

oraz testu nieprzemienności:

```text
Φ∘C vs C∘Φ
↑∘C vs C∘↑
```

Jeśli to domkniemy, przepływ zacznie być jawny jako groupoid legalnych strzałek, nie jako jedna martwa funkcja.

## Claim boundary

```text
PASS:
- 538/538 mają complement core na warstwie s/ξ/edge.
- 412/538 wraca powierzchniowo jako czysty C.
- 126/538 wymaga złożenia C z fazą albo skalą.
- non-inside smooth-band cases prawie wszystkie są composite-return.

OPEN:
- jawny C_packet(P_in).
- formalna algebra kompozycji G_return.
- off-line exclusion jako illegal holonomy.
- all-n theorem.
```
