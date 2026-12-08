# MRK‑RIL 1.0 — zamrożona specyfikacja języka pośredniego

**Status:** `FROZEN_v0.24A`  
**Zakres:** wspólna składnia i semantyka adapterów filarów MRK.  
**Poza zakresem:** teza, że dwa filary realizują ten sam mechanizm fizyczny.

## 1. Cel

MRK‑RIL jest minimalną reprezentacją pośrednią pomiędzy matematyką natywną filaru a wspólnym jądrem relacyjnym. Nie zastępuje równań filaru. Określa tylko:

1. jakie typy i porty istnieją;
2. jakie przejścia można legalnie składać;
3. co jest transportem, zapisem i zmianą chartu;
4. jakie różnice obserwator może bezpiecznie wyilorazować;
5. kiedy rozszerzenie sygnatury jest formalnie dozwolone.

## 2. Obiekty podstawowe

### 2.1 Typ i port

Port `p` oznacza lokalny interfejs, na którym instrukcja może się rozpocząć lub zakończyć. Generator ma osąd typowy:

\[
a:p\to q.
\]

Słowo jest legalne tylko wtedy, gdy końcowy port jednej strzałki zgadza się z portem początkowym następnej.

### 2.2 Stan semantyczny i reprezentacja

Adapter rozdziela:

- **stan semantyczny** — to, co ma znaczenie dla obserwatora filaru;
- **reprezentację/chart** — sposób zapisania tego samego stanu;
- **ledger ścieżki** — uporządkowany zapis wykonanych instrukcji.

`RECHART` może zmienić reprezentację, ale nie stan semantyczny. `WRITE` może zmienić stan semantyczny. `ROUTE` przenosi stan przez zadeklarowaną relację.

### 2.3 Obserwator

Obserwator jest jawną funkcją:

\[
O:S\to Y.
\]

Nie istnieje „minimalna pamięć” bez określenia obserwatora i zbioru legalnych przyszłych kontynuacji.

## 3. Zamrożony alfabet operacyjny

### `ROUTE`

\[
\frac{a:p\to q\qquad \operatorname{port}(s)=p}
     {s\xrightarrow{\operatorname{ROUTE}(a)}s',\quad \operatorname{port}(s')=q}
\]

`ROUTE`:

- zachowuje kolejność;
- podlega kontroli typów;
- nie może po cichu zamieniać `ab` na `ba`;
- może być częściowe — nielegalna kompozycja daje `TYPE_BLOCKED`.

### `WRITE`

\[
s\xrightarrow{\operatorname{WRITE}(w)}s'.
\]

`WRITE` zmienia nośnik lub ledger semantyczny. Adapter musi podać:

- nazwę zapisu;
- jawny skutek;
- jednostkę lub operacyjne prawo kosztu, jeśli używa słowa „energia”;
- obserwator odróżniający zapis od braku zapisu.

### `RECHART`

\[
s\xrightarrow{\operatorname{RECHART}(c)}s_c,
\qquad O(s_c)=O(s)
\]

dla obserwatorów deklarowanych jako chart‑invariant. Zmiana reprezentacji bez metadanych odwrotnych jest błędem, nie `RECHART`.

### `EXTEND` — metaoperacja zablokowana

`EXTEND` nie jest zwykłą instrukcją filaru. Jest dozwolone tylko z certyfikatem:

\[
\boxed{
\operatorname{CLOSED}
\land
\operatorname{FUTURE\_DISTINGUISHABLE}
\land
\operatorname{NONEXACT\_IN\_FROZEN\_LANGUAGE}
}
\]

Warunek pochodzi bezpośrednio z v0.23L. Brak któregokolwiek członu blokuje rozszerzenie.

## 4. Konstrukcje pochodne

Nie są nowymi czasownikami jądra.

### `FOLD`

Dla historii `h` i obserwatora `O`:

\[
[h]_O=\{h':h'\sim_O h\},
\]

przy czym

\[
h\sim_O h'
\iff
\forall z\in\operatorname{Future}(h,h'):\ O(hz)=O(h'z).
\]

### `RESIDUAL`

Residual jest minimalną różnicą pomiędzy realizacjami, której nie wolno usunąć, jeśli może zmienić legalną przyszłość. Sam fakt, że dwa ledgery są różne, nie certyfikuje residualu predykcyjnego.

### `HOLONOMY`

Uporządkowany efekt zamkniętej ścieżki. Holonomia zależy od kolejności i orientacji, o ile obserwator ich nie ilorazuje.

### `CLOSE`

Test, czy brzeg lub residual dostępny bieżącemu obserwatorowi domknął się do elementu neutralnego.

### `CARRY`

Licznik ukończonych bloków. Carry nie tworzy automatycznie autonomicznego prawa wyższej skali.

### `LIFT`

Prawo działania bloku na wyższej skali. Lift wymaga dobrze określonego skutku niezależnego od reprezentanta i sposobu refinowania.

## 5. Kontrakt adaptera

Każdy adapter musi zadeklarować:

- `adapter_id`, filar, wersję i poziom dowodu;
- typy/porty;
- generatory z domeną i kodomeną;
- obserwatorów;
- dozwolone `WRITE` i `RECHART`;
- maksymalny poziom komórkowy;
- granicę roszczeń i pochodzenie danych.

Musi implementować:

```text
port
route
write
rechart
observe
semantic_key
encode
decode
```

Adapter nie może dopisać nowego prymitywu jądra. Może definiować własne symbole wyłącznie jako argumenty zamrożonych instrukcji.

## 6. Poziomy konformancji

| Poziom | Znaczenie |
|---|---|
| S0 | obiekty filaru można zakodować |
| S1 | `decode(encode(x))` zachowuje zadeklarowane obserwable |
| S2 | typy, legalne przejścia i kolejność są zachowane |
| S3_STRUCTURAL | skutki zadeklarowanych interwencji adaptera są zachowane |
| S3_PHYSICAL | zachowane są skutki rzeczywistej interwencji przyczynowej |
| S4_SCHEMA | ten sam interpreter i obowiązki formalne przechodzą bez zmian rdzenia |
| S4_MECHANISM | ten sam zamrożony iloraz/operator przenosi się bez dostrajania |

v0.24A wymaga `S3_STRUCTURAL + S4_SCHEMA`. Nie wymaga i nie deklaruje `S3_PHYSICAL` ani `S4_MECHANISM`.

## 7. Poziomy dowodu

- `FORMAL` — wynik definicyjny lub dowód symboliczny;
- `EXHAUSTIVE` — pełny przegląd zadeklarowanego skończonego nośnika;
- `SYNTHETIC` — dane lub interwencja wygenerowana;
- `MEASURED` — dane pomiarowe z pochodzeniem;
- `MEASURED_INPUT_SYNTHETIC_INTERVENTION` — wejście pomiarowe, interwencja offline;
- `OPEN` — brak certyfikacji.

## 8. Reguły stop

1. Podobny wykres nie jest bisymulacją.
2. Wysoka jakość predykcji w dwóch filarach nie jest wspólnym mechanizmem.
3. Niska jakość predykcji nie unieważnia poprawności języka pośredniego.
4. Residual ledgera nie staje się pamięcią predykcyjną bez świadka przyszłości.
5. `RECHART` bez dokładnej mapy odwrotnej jest zmianą danych.
6. `WRITE` na zmierzonych danych wykonane offline nie jest interwencją fizyczną.
7. Każdy holdout musi ujawniać, czy był naprawdę zaślepiony.

## 9. Niezmiennik architektoniczny

Każdy filar kompiluje się do wspólnej frazy:

\[
\boxed{
\text{porty}
\to\text{uporządkowana ścieżka}
\to\text{obserwator}
\to\text{iloraz}
\to\text{residual/holonomia}
\to\text{fold/carry/lift}
\to\text{readout/interwencja}
}
\]

To jest zamrożenie języka, nie zamrożenie jednej ontologii fizycznej.
