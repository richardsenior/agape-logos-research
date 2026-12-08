# RELATIONAL_NATIVE_QUERY_LANGUAGE v0.1

Pierwszy wykonawczy język projektu, który rozdziela:

\[
\boxed{
\text{znaczenie formalnej operacji}
\neq
\text{kod częstościowy słowa}
\neq
\text{uporządkowana gramatyka zdania}
}
\]

## Najważniejszy wynik

Na source-locked korpusie dokładnie 10 000 słów powstał automatyczny codebook:

```text
2  → to
3  → i
5  → w
7  → się
11 → jest
13 → że
```

Jest to dobry kodek kompresji badanego tekstu, lecz nie ontologia liczb.

Niezależnie, zamrożony rejestr typowanych operacji daje:

```text
P2 : C0_NODE_STATE → C1_EDGE_RELATION
     różnica / gradient

P3 : C1_EDGE_RELATION → C0_NODE_STATE
     pomiędzy / zwrot relacji
```

Dla nagiego:

```text
Co znaczy 6 jako operator?
```

runtime zwraca `ROUTE`, ponieważ istnieją co najmniej dwa legalne programy:

\[
P_3\circ P_2:C^0\to C^0,
\qquad
P_2\circ P_3:C^1\to C^1.
\]

Dla jednoznacznego pytania:

```text
Co znaczy 6 jako P3 po P2 na węzłach
w przepływie gradientowym?
```

wynik brzmi:

```text
PASS
P3 ∘ P2 = d* d = L0
x_dot = -L0 x
semantic readback = STABILIZATION
```

Certyfikat:

\[
\frac{d}{dt}\frac12\|x\|^2
=-x^TL_0x
=-\|dx\|^2\le0.
\]

To jest algorytmiczne rozwinięcie znaczenia liczby złożonej z:

```text
faktoryzacji
+ kolejności
+ typów
+ nośnika
+ runtime'u
+ certyfikatu
```

Nie jest ręcznym słownikiem każdej liczby.

## Co z `4` i `16`

`4=2²` oraz `16=2⁴` nie dostają automatycznej nazwy. `P2∘P2` jest w obecnym typowaniu nielegalne, a wykładnik może oznaczać krotność, harmoniczną, iterację lub głębokość rafinacji. Pytanie zwraca `ROUTE`, zamiast wybierać interpretację po fakcie.

## Jak tekst staje się relacją

```text
tekst
→ znormalizowane słowa
→ prime inventory
→ ordered prime code
→ directed adjacency
→ relational word profiles
```

Dwa zdania z tym samym zestawem słów mają ten sam prime inventory, lecz mogą mieć różny AST i różne krawędzie. Faktoryzacja jest ledgerem składu; kolejność pozostaje osobnym kanałem.

## Co rzeczywiście nauczył korpus

W korpusie:

```text
gradient      2 wystąpienia
pomiędzy     23 wystąpienia
stabilność    3 wystąpienia
równowaga     2 wystąpienia
różnica       1 wystąpienie
```

Automatyczne profile lewo/prawo/bridge zostały zbudowane, ale rankingi są zdominowane przez częste słowa gramatyczne. Werdykt:

```text
STRUCTURAL_PASS__LEXICAL_SEMANTICS_ROUTE
```

Czyli mechanizm relacyjnego czytania tekstu działa, lecz sam lokalny korpus nie ustala unikalnie, że `2` ma nazywać się „gradient”. Tę orientację zapewnia typowany operator lub eksperyment.

## Pytania działające w v0.1

```bash
rnql ask "Co znaczy 2 jako operator?"
rnql ask "Co znaczy 2 jako kod korpusu?"
rnql ask "Co znaczy 2?"
rnql ask "Co znaczy 6 jako operator?"
rnql ask "Co znaczy 6 jako P3 po P2 na węzłach w przepływie gradientowym?"
rnql ask "Co znaczy 16?"
rnql ask "Rozłóż relacyjnie zdanie to i to"
rnql ask "Jaka jest różnica częstotliwości kanałów wodoru J12 i J32 w próżni?"
rnql ask "Jaka jest formuła peptydu GAS?"
rnql ask "Jaka jest struktura białka hemoglobina?"
```

Ostatnie pytanie daje `ROUTE` i listę brakującego środowiska, obserwatora oraz zespołu konformerów.

## Instalacja

```bash
python -m venv .venv
. .venv/bin/activate
pip install .
rnql repl
```

Projekt nie ma zależności runtime.

## Struktura dokumentacji

- `docs/ARCHIVE_AUDIT_PL.md` — wcześniejsze próby i ich granice;
- `docs/ALGORYTM_INDUKCJI_SEMANTYKI_PL.md` — 10k słów → profile relacji;
- `docs/PIERWSZE_JAKO_OPERATORZY_PL.md` — `1`, `2`, `3`, `6`, `16`;
- `docs/OD_TEKSTU_DO_RELACJI_PL.md` — faktoryzacja zdań;
- `docs/OD_ATOMU_DO_BIALKA_PL.md` — wspólny kontrakt między domenami;
- `docs/KOD_I_STRUKTURA_PL.md` — moduły i API;
- `spec/RNQL_CONTRACT_v0_1.md` — kontrakt normatywny;
- `spec/syntax.ebnf` — składnia kanoniczna;
- `CLAIM_LEDGER.md` — statusy twierdzeń.

## Granica naukowa

v0.1 nie dowodzi, że pierwsze posiadają naturalne polskie znaczenia ani że sześć jest ontologicznie stabilnością. Pokazuje dokładniejszy mechanizm:

\[
\boxed{
\text{liczba}
\to
\text{inwentarz pierwszych}
\to
\text{typowany program}
\to
\text{runtime}
\to
\text{certyfikowana sentencja}
}
\]

Właśnie ten mechanizm może być rozszerzany aż do białka bez zmiany zamrożonego kernela.
