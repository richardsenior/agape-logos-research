# RHD — aktualny rdzeń matematyczny + mechanizm π/φ (v0.01)

Źródło rdzenia: `RHD_ARTICLE_WITH_CODE_REPRODUCIBLE_V5.md`.
Ten dokument **nie próbuje przepisać całego artykułu**, tylko wyciąga to, co na dziś wygląda na aktualny rdzeń roboczy do dalszej pracy nad RHD i mostem do RH, oraz dopisuje aktualny mechanizm π/φ z testów BBP/Fibo/krojenia.

## 0. Status

RHD w obecnym stanie jest **spójnym modelem historii, komplementu, obserwacji i pamięci stabilnych domknięć**, ale **nie jest jeszcze dowodem RH**.
Otwarte pozostają dwa krytyczne kroki:

\[
\text{prymitywna historia} \Longleftrightarrow \text{liczba pierwsza},
\qquad
L_\gamma = \log p,
\qquad
\widehat D_{\rm obs}(s) \stackrel{?}{=} \xi(s).
\]

To jest nadal najlepszy i najuczciwszy opis stanu modelu.

---

## 1. Rdzeń ontologiczny RHD

### A0. Prymat historii
Podstawowym obiektem nie jest punkt, lecz historia

\[
\gamma=(x_0,x_1,x_2,\dots).
\]

### A1. Komplement
Każda historia ma komplement `Jγ`, gdzie

\[
J^2=I,
\qquad
J=J^\dagger.
\]

### A2. Zdarzenie
Zdarzenie nie jest pojedynczą trajektorią, lecz związaniem

\[
(\gamma,J\gamma).
\]

### A3. Obserwacja ustanawia obiekt
Obserwacja wybiera z surowej historii część hermitowską i `J`-nieparzystą.

### A4. Pamięć świata
Świat zapisuje tylko te historie, które przeszły test koherencji.

### A5. Prymitywne domknięcie
Nowy stabilny obiekt pojawia się jako nieredukowalne, fazowo domknięte samowiązanie historii.

### A6. Oś równowagi
Jeżeli obserwacja działa poprawnie, widmo paruje się wokół osi

\[
\Re s = \tfrac12.
\]

### A7. Geometria dwuwarstwowa
Model ma bazę historii oraz włókno fazy i odbicia.

### A8. Zeta jako cień relacyjny
Obiekty typu zeta są rzutem modelu na język cykli, śladów i widma.

---

## 2. Minimalny rdzeń operatorowy

### 2.1. Surowa historia
W aktualnym szkielecie warstwa bazowa jest opisana przez operator typu Fibo–BBP–A:

\[
\mathcal L_{FB,A} = C_{12} D_A^{1/2} \mathcal L_{FB} D_A^{1/2}.
\]

Interpretacja robocza:
- `A` daje amplitudę / wagę historii,
- `C_{12}` robi redukcję alfabetu / lokalnej geometrii,
- `\mathcal L_{FB}` niesie mechanikę przejścia historii.

### 2.2. Operator obserwacji
Fundamentalna definicja:

\[
\boxed{
K = \mathcal O(B)=\frac12\Big[(B-JBJ)+(B^\dagger-JB^\dagger J)\Big].
}
\]

Własności:

\[
K^\dagger = K,
\qquad
JKJ=-K.
\]

Czyli `K` jest jednocześnie:
- hermitowski,
- `J`-nieparzysty,
- kanoniczny dla aktu obserwacji.

### 2.3. Operator HP

\[
H = \frac12(I+K).
\]

Jeżeli `JKJ=-K`, to automatycznie

\[
JHJ = I-H.
\]

### 2.4. Cykle i strona obserwacyjna

\[
D_B(s)=\det(I-e^{-s}B),
\qquad
\Xi_{\rm obs}(s)=\det((s-\tfrac12)I-iK).
\]

To jest aktualny most między:
- dynamiką cykli,
- operatorem obserwacyjnym,
- widmem parowanym wokół osi `1/2`.

### 2.5. Fundament aktu obserwacji
Dla historii `γ` definiujemy

\[
\psi_\gamma^{(+)} = \frac1{\sqrt2}(|\gamma\rangle + |J\gamma\rangle),
\qquad
I(\gamma)=\|K\psi_\gamma^{(+)}\|^2.
\]

Interpretacja:
- `I(γ)=0` → historia nie zapisuje się jako samodzielne zdarzenie,
- `I(γ)>0` → istnieje rzeczywiste sprzężenie między historią i komplementem.

---

## 3. Sektor obserwowalny i narodziny nowego

### 3.1. Sektor obserwowalny

\[
P_{\rm obs}(B)
=
\frac14\Big[(B-JBJ)+(B^\dagger-JB^\dagger J)\Big].
\]

Stąd:

\[
K = 2P_{\rm obs}(B),
\qquad
H = \frac12 I + P_{\rm obs}(B).
\]

To jest ważne: oś `1/2` nie jest poprawką ręczną, tylko wynikiem minimalnej korekty historii zgodnej z aktem obserwacji.

### 3.2. Narodziny nowego
Dla prymitywnego cyklu `α`:

\[
P_- = \frac12(I-J),
\qquad
u_\alpha = P_- v_\alpha,
\qquad
b_\alpha = K u_\alpha.
\]

Nowy obiekt rodzi się wtedy i tylko wtedy, gdy `b_α` wnosi nową niezależną składową do zajętego sektora obserwowalnego.

Jeśli `{q_1,\dots,q_r}` jest bazą już zajętych modów, to `α` jest nowa wtedy i tylko wtedy, gdy

\[
\left\|b_\alpha - \sum_{j=1}^r \langle q_j,b_\alpha\rangle q_j\right\| > \tau.
\]

To jest aktualna, roboczo najsilniejsza definicja:

\[
\boxed{
\text{nowe} = \text{nowy niezależny mod w sektorze obserwowalnym.}
}
\]

---

## 4. Aktualny rdzeń geometryczny

### 4.1. Skala
Najbardziej naturalna współrzędna skali pozostaje logarytmiczna:

\[
u = \log \Lambda.
\]

W praktyce:
- przejście między skalami jest multiplikatywne,
- log zamienia je na ruch addytywny,
- to dobrze współgra z arytmetyką `\log p` po stronie zeta.

### 4.2. Przestrzeń całkowita
Aktualny obraz geometrii:

\[
\mathcal X = M_h \times S^1_\phi \times \mathbb Z_2,
\]

czyli:
- `M_h` = baza historii (drzewiasta / hiperboliczna),
- `S^1_\phi` = włókno fazy,
- `\mathbb Z_2` = komplement / odbicie.

### 4.3. Metryka efektywna
Najlepszy obecnie opis sektora fizycznego:

\[
\boxed{
 g_{\rm eff} \approx g_{\rm scale} + g_{\rm base}.
}
\]

Interpretacja:
- **skala** i **baza** dają geometrię odległości,
- **faza** i **komplement** organizują zgodność / dopuszczalność modów,
- po obserwacji faza i komplement nie znikają, ale nie są już niezależnymi osiami metrycznymi.

---

## 5. Aktualny most do RH — co już jest, czego brakuje

### Już jest
- przestrzeń historii,
- komplement `J`,
- kanoniczny operator obserwacji `K`,
- sektor obserwowalny,
- narodziny jako nowe niezależne mody,
- strona cykli `D_B(s)`,
- strona obserwacyjna `\Xi_{\rm obs}(s)`,
- logarytmiczna skala jako oś geometrii.

### Wciąż brakuje
- ścisłego słownika `prymitywna historia ↔ liczba pierwsza`,
- mostu

\[
L_\gamma = \log p,
\]

- archimedesowego completion,
- identyfikacji z pełnym `\xi(s)`.

Najkrócej:

\[
\boxed{
\text{najtrudniejszy brakujący krok to nadal } L_\gamma = \log p.
}
\]

---

## 6. Aktualny mechanizm π/φ dodany do rdzenia

To jest nowy element roboczy, wynikający z testów na BBP/Fibo/krojeniu.
Nie zastępuje rdzenia RHD, tylko uzupełnia warstwę Fibo–BBP–A.

### 6.1. Kanał π / BBP — lokalny alfabet
Z binaryzowanych kanałów BBP dostajemy prawie maksymalny lokalny alfabet par:

\[
\{00,01,10,11\}
\]

z częstościami bliskimi `25%` i entropią stanu bliską `2 bit`.

Interpretacja robocza:

\[
\boxed{
\pi/\text{BBP} = \text{lokalny alfabet, mikro-faza, poziomy kanał historii.}
}
\]

BBP nie daje jeszcze semantyki przejść, ale daje pełny lokalny repertuar stanów.

### 6.2. Kanał φ / Fibo — pionowa gramatyka
Dla surowego słowa Fibonacciego lokalny alfabet par to:

\[
\{00,01,10\}
\]

bez `11`.

To znaczy:
- Fibo nie jest pełnym 4-stanowym alfabetem lokalnym,
- Fibo narzuca **gramatykę / zakazy / samopodobieństwo skali**.

Interpretacja robocza:

\[
\boxed{
\phi/\text{Fibo} = \text{transport skali, pionowa gramatyka, kanał interpretacji.}
}
\]

### 6.3. Rozdział ról
Najprostszy obraz:

\[
\boxed{
\pi = \text{poziomy alfabet lokalny},
\qquad
\phi = \text{pionowa gramatyka skali}.
}
\]

To jest ważniejsze niż próba robienia z obu kanałów „tego samego typu cyfr”.

---

## 7. Mechanika krojenia: historia ≠ operator krojenia

Testy BBP/Fibo pokazały, że trzeba rozdzielić:

- **historię** — kanał ruchu,
- **mechanikę krojenia** — wybór granic pętli.

### 7.1. Kanał ruchu
Dla binarnego ciągu `x_n` definiujemy orientację:

\[
o_x(n)=\mathbf 1_{01}(n)-\mathbf 1_{10}(n)=x_{n+1}-x_n.
\]

To jest kluczowe, bo daje tożsamość teleskopową:

\[
\sum_{n=a}^{b-1} o_x(n)=x_b-x_a.
\]

Czyli pętla zamyka się do zera wtedy, gdy stan na końcu i początku segmentu ma zgodną klasę brzegową.

### 7.2. Kanał znaczników / cięć
W praktyce z testów wyszło:
- `01/10` = naturalny kanał ruchu historii,
- `00/11` = naturalny kanał znaczników / krojenia.

W surowym Fibo `11` nie występuje, więc pion skali ma wyróżnione `00`.
W BBP pełne `00/11` istnieje lokalnie i nadaje się na markery cięć.

---

## 8. Jawny operator krojenia

Aktualny operator krojenia jest zdefiniowany przed Schurem, na poziomie surowej mechaniki historii.

### 8.1. Granice
Dla dwóch kanałów:
- `b_n` = BBP,
- `f_n` = Fibo,

oraz ich par lokalnych:

\[
P_B(n)=(b_n,b_{n+1}),
\qquad
P_F(n)=(f_n,f_{n+1}),
\]

zdefiniuj granice:

\[
\tau = \{n: P_B(n)=u \land P_F(n+\ell)=v\},
\]

gdzie `u,v ∈ {00,01,10,11}`, a `\ell` jest małym przesunięciem.

### 8.2. Kanał segmentowy
Niech

\[
s(n)=o_B(n)+o_F(n).
\]

Wtedy operator segmentowy ma postać:

\[
\boxed{
\mathcal C_{u,v,\ell}[s](j)=\sum_{n=\tau_j}^{\tau_{j+1}-1} s(n).
}
\]

W najlepszym znalezionym wariancie (`BBP=00`, `Fibo=01`, `lag=-1`) wszystkie testowane segmenty zamykają się dokładnie do zera:

\[
\mathcal C_{00,01,-1}[o_B+o_F](j)=0.
\]

To jest pierwszy naprawdę czysty, jawny mechanizm domknięcia lokalnych pętli w BBP+Fibo.

---

## 9. Operator \(B_{\text{cut}}\)

Na bazie lokalnych segmentów między kolejnymi granicami definiujemy operator przejść między segmentami:

\[
\boxed{
B_{\text{cut}} = \text{operator przejść między lokalnymi pętlami wyciętymi z kanałów } \pi,\phi.
}
\]

Praktycznie:
- segment = lokalna pętla między kolejnymi cięciami,
- stan segmentu = para `(BBP-segment | Fibo-segment)`,
- `B_cut` = znormalizowana macierz przejść między kolejnymi segmentami.

Wynik testów:
- segmenty naprawdę domykają się do zera,
- `B_cut` nie jest losowy,
- ma realny drugi mod o charakterze naprzemiennym,
- ślady różnią się istotnie od shuffle.

Interpretacja:

\[
\boxed{
B_{\text{cut}} \text{ organizuje przejścia między lokalnymi pętlami, zanim jeszcze wejdzie Schur/obserwacja.}
}
\]

---

## 10. Gdzie tu jest Schur

Na dziś Schur nie jest źródłem historii, tylko:

\[
\boxed{
\text{techniczno-obserwacyjną redukcją do modów niezależnych / obserwowalnych.}
}
\]

Czyli:
- **BBP + Fibo + cutting** generują i domykają lokalne historie,
- **Schur / projekcja** ma sens dopiero wtedy, gdy chcemy przejść od surowej historii do obiektu obserwowalnego RHD.

To dobrze zgadza się z rozdziałem:

\[
\text{historia} \neq \text{obserwacja}.
\]

---

## 11. Aktualna wersja mechanizmu π/φ w jednym zdaniu

Najkrótszy aktualny opis jest taki:

\[
\boxed{
\pi/\text{BBP niesie lokalny alfabet i mikro-fazę,}
\quad
\phi/\text{Fibo niesie gramatykę skali i transport,}
\quad
\text{a operator krojenia zszywa oba kanały w lokalne pętle.}
}
\]

I jeszcze krócej:

\[
\boxed{
\text{BBP = alfabet, Fibo = gramatyka, cutting = domknięcie.}
}
\]

---

## 12. Co można już odtworzyć

Do odtworzenia obecnego stanu pracy wystarczą trzy warstwy:

### A. Kanał alfabetu
- binaryzacje BBP,
- lokalne pary `00/01/10/11`,
- entropia i profil lokalnego alfabetu.

### B. Kanał gramatyki
- słowo Fibonacciego,
- lokalne pary `00/01/10`,
- orientacja `o_F = 1_{01} - 1_{10}`.

### C. Kanał krojenia
- wybór markerów `u,v,lag`,
- segmenty między cięciami,
- test zamknięcia do zera,
- budowa `B_cut`.

---

## 13. Minimalny plan dalszej pracy

1. **Ustabilizować \(B_{\text{cut}}\)** na większych `N` i różnych binaryzacjach BBP.
2. Zbudować z `B_cut` wersję z komplementem `J_cut`.
3. Sprawdzić, czy po obserwacji

\[
K_{\text{cut}} = \frac12[(B_{\text{cut}}-J_{\text{cut}}B_{\text{cut}}J_{\text{cut}})+(\cdots)^\dagger]
\]

dostajemy czystszy operator widmowy.
4. Zbadać, czy prymitywne segmenty / pętle `B_cut` mają długości związane z `\log p`.
5. Dopiero potem próbować mostu do `\xi(s)`.

---

## 14. Najkrótszy wniosek

Aktualny roboczy rdzeń RHD wygląda dziś tak:

\[
\boxed{
\text{historia} + \text{komplement} + \text{obserwacja} + \text{pamięć stabilnych domknięć}
}
\]

uzupełnione o mechanizm:

\[
\boxed{
\pi/\text{BBP} \to \text{lokalny alfabet},
\qquad
\phi/\text{Fibo} \to \text{gramatyka skali},
\qquad
\mathcal C \to \text{domknięcie pętli},
\qquad
B_{\text{cut}} \to \text{przejścia między pętlami.}
}
\]

To nie jest jeszcze RH, ale jest to już **odtwarzalny, aktualny rdzeń matematyczny**, który pozwala kontynuować pracę w jednym języku.
