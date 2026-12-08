# Formalizm D+T+C+W

## Reguła sensu zamiast słowa

Jednostką indukcji jest:

\[
r=(\ell,u,f,\tau,\Gamma,O),
\]

gdzie:

- \(\ell\) — lemat;
- \(u\) — część mowy;
- \(f\) — rama argumentów;
- \(\tau\) — sygnatura typów;
- \(\Gamma\) — kontekst;
- \(O\) — kandydat na operator formalny.

To usuwa fałszywe założenie, że jedno słowo musi mieć jedno globalne znaczenie.

## Tor D

Dla prototypu operatora \(a\) i profilu kandydata \(b\) używamy dokładnego przecięcia histogramów:

\[
S(a,b)=\sum_x\min\left(\frac{a_x}{\sum a},\frac{b_x}{\sum b}\right).
\]

`PASS` nie zależy od progu. Kandydat musi ściśle dominować wszystkie zadeklarowane kontrasty w obu splitach i obu wymaganych kanałach.

## Tor T

\[
\operatorname{sig}(r)=\operatorname{sig}(O).
\]

Rzeczownik `wspomnienie` może oznaczać zawartość pamięci, lecz nie spełnia:

\[
\texttt{EXPERIENCE→MEMORY_STATE}.
\]

## Tor C

Rama musi odróżniać sens operacyjny od polisemii. Przykład:

```text
observer measures system through instrument  → OBSERVE
rod measures two metres                      → EXTENT, nie OBSERVE
```

## Tor W

Świadek nie jest przykładem słownika. Jest wykonywalnym prawem operatora. Dla różnicy:

\[
d(x)_{u\to v}=x_v-x_u,
\qquad
d(x)_{v\to u}=-d(x)_{u\to v}.
\]

## Decyzja

\[
\operatorname{Promote}(r)=\texttt{PASS}
\iff
D=T=C=W=\texttt{PASS}.
\]

Twarda sprzeczność typu, kontrastu albo świadka daje `BLOCK`. Brak lub słabość danych korpusowych daje `ROUTE`.
