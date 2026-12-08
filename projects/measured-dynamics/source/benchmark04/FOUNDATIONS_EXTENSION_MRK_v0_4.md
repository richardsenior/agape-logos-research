# MRK v0.4 — fundament bramy pomiarowej

## Minimalne jądro relacji: zewnętrzny transfer łańcucha residualu

### Status dokumentu

Dokument rozszerza MRK v0.1–v0.3 o pierwszą bramę na publicznych danych pomiarowych. Nie jest artykułem. Rozdziela:

1. definicje;
2. twierdzenia dokładne w obrębie protokołu;
3. certyfikaty obliczeniowe;
4. wyniki empiryczne;
5. wyniki negatywne;
6. otwarte zobowiązania dowodowe.

---

## 1. Przejście od residualu lokalnego do residualu układu

Niech obserwowana trajektoria będzie parą

\[
D=(u_{0:T-1},y_{0:T-1}),
\]

gdzie \(u_t\) jest wejściem środowiska, a \(y_t\) obserwacją układu. Na teście model może znać wyłącznie

\[
\mathcal I_T=(u_{0:T-1},y_{0:I-1}),
\]

gdzie \(I=50\) jest dozwolonym odcinkiem inicjalizacji. Ogon \(y_{I:T-1}\) nie może uczestniczyć w generowaniu predykcji.

Dla modelu \(M\) definiujemy swobodną predykcję

\[
\widehat y^{(M)}_{I:T-1}
 =F_M(u_{0:T-1},y_{0:I-1})
\]

oraz residual trajektorii

\[
r_M(t)=y_t-\widehat y^{(M)}_t.
\]

v0.4 nie przypisuje typu każdemu \(r_M(t)\) oddzielnie. Rozpoznaje **minimalny łańcuch rozszerzeń klasy modelu**, który stabilnie zmniejsza residual na wielu oknach walidacyjnych.

---

## 2. Gramatyka napraw

Początkową klasą jest

\[
M_0=\texttt{RETURN},
\]

czyli lokalna autoregresja po normalizacji, zachowaniu orientacji czasu i dozwolonej inicjalizacji.

Biblioteka operacji jest skończona:

\[
\mathcal A=
\{\texttt{PORT},\texttt{REFINE},\texttt{EXTEND},
\texttt{BRANCH},\texttt{CYCLE}\}.
\]

Każda operacja jest morfizmem między klasami modeli:

\[
a:M\longmapsto a[M].
\]

Interpretacje operacyjne:

\[
\begin{aligned}
\texttt{PORT}:&\quad \text{dodać obserwowane wejście środowiska},\\
\texttt{REFINE}:&\quad \text{dodać gładkie współrzędne głębszego przekroju},\\
\texttt{EXTEND}:&\quad \text{zwiększyć głębokość pamięci czasowej},\\
\texttt{BRANCH}:&\quad \text{dodać orientowane współrzędne gałęzi/progu},\\
\texttt{CYCLE}:&\quad \text{dodać stany pamięci pętli i orientacji cyklu}.
\end{aligned}
\]

Zależności typów są jawne:

\[
\texttt{BRANCH}\Rightarrow\texttt{PORT},
\qquad
\texttt{CYCLE}\Rightarrow\texttt{PORT}.
\]

---

## 3. Podpis aktywnej odpowiedzi residualu

Dla zamrożonych okien walidacyjnych \(W_1,W_2,W_3\) niech

\[
L_j(M)=\operatorname{NRMSE}_{W_j}(M)
\]

w trybie free-run, a

\[
L(M)=\operatorname{median}_{j=1}^3L_j(M).
\]

Dla operacji \(a\) i jej dopasowanej kontroli \(a^\circ\) definiujemy podpis

\[
\Sigma(a\mid M)=
\bigl(
G(a\mid M),
G_\circ(a\mid M),
\omega(a\mid M),
\omega_\circ(a\mid M),
\chi(a[M])
\bigr),
\]

gdzie

\[
G(a\mid M)=\frac{L(M)-L(a[M])}{L(M)},
\]

\[
G_\circ(a\mid M)=
\frac{L(a^\circ[M])-L(a[M])}{L(a^\circ[M])},
\]

\(\omega\) jest odsetkiem okien wygranych, a \(\chi\) częstością uruchomienia strażnika stabilności.

Operacja przechodzi, gdy

\[
G\ge0.02,
\qquad
\omega\ge\frac23,
\qquad
\chi\le10^{-3},
\]

oraz — jeśli istnieje matched control —

\[
G_\circ\ge0.05,
\qquad
\omega_\circ\ge\frac23.
\]

Łańcuch jest budowany zachłannie:

\[
M_{k+1}=a_k[M_k],
\]

gdzie \(a_k\) jest przechodzącą operacją o największym \(G\). Jeśli żadna operacja nie przechodzi, następuje stop.

---

## 4. Twierdzenie V4.1 — izolacja ogona testowego

### Teza

Jeżeli predyktor ma postać

\[
\widehat y_{I:T-1}=F_M(u_{0:T-1},y_{0:I-1}),
\]

to dla dowolnych dwóch sekwencji \(y,y'\) spełniających

\[
y_{0:I-1}=y'_{0:I-1}
\]

zachodzi

\[
F_M(u,y_{0:I-1})=F_M(u,y'_{0:I-1}).
\]

### Dowód

Argumenty funkcji \(F_M\) są identyczne. Ogon obserwacji nie należy do dziedziny informacji predyktora. Zatem wyniki są identyczne. \(\square\)

### Certyfikat implementacyjny

W każdym teście zastąpiono niedostępny ogon \(y_{I:T-1}\) stałą \(10^9\). Maksymalna zmiana predykcji wyniosła dokładnie

\[
0.
\]

Twierdzenie certyfikuje brak bezpośredniego przecieku ogona do symulatora. Nie certyfikuje niezależnej prerejestracji całego procesu badawczego. Lokalny przedtestowy seal obejmował protokół konfiguracyjny, nie pełny obraz kodu; bieżący kod zostaje utrwalony dopiero w końcowym inwentarzu SHA-256.

---

## 5. Twierdzenie V4.2 — warunkowa swoistość operacji

### Teza

Jeżeli operacja \(a\) oraz kontrola \(a^\circ\):

1. mają porównywalny budżet reprezentacyjny;
2. różnią się wyłącznie badaną strukturą relacyjną;
3. są dopasowane i oceniane w tym samym protokole;
4. \(a\) stabilnie przewyższa \(a^\circ\) na wielu oknach,

wtedy wynik stanowi certyfikat, że sama dodatkowa pojemność nie wystarcza do wyjaśnienia poprawy **w granicach danej pary modeli**.

### Granica

Nie wynika stąd, że \(a\) jest jedyną możliwą reprezentacją ani że odpowiada unikalnemu mechanizmowi fizycznemu. Certyfikat jest względny wobec dobranej kontroli i biblioteki.

---

## 6. Definicja zewnętrznego certyfikatu transferu

Niech \(M^*\) będzie łańcuchem wybranym wyłącznie na części rozwojowej, a \(M^{-a}\) jego ablacją bez centralnej operacji \(a\). Na niewidzianym teście definiujemy

\[
\Gamma_{\rm ext}(a)=
\frac{\operatorname{RMSE}(M^{-a})-
\operatorname{RMSE}(M^*)}
{\operatorname{RMSE}(M^{-a})}.
\]

Operacja ma certyfikat transferu v0.4, gdy:

\[
\Gamma_{\rm ext}(a)\ge\tau,
\]

symulacja jest stabilna, ogon testu jest przyczynowo niewidoczny, a znak poprawy jest zgodny w odpowiednim audycie blokowym. Użyto:

\[
\tau=0.05
\]

dla układów pomiarowych i

\[
\tau=0.10
\]

dla dodatniej kontroli Bouc–Wena.

---

## 7. Wynik V4.E1 — Silverbox

Wybrano

\[
\texttt{RETURN}
\rightarrow\texttt{PORT}
\rightarrow\texttt{REFINE}
\rightarrow\texttt{EXTEND}.
\]

Na trzech oficjalnych przekrojach testowych uzyskano:

\[
\begin{array}{lcc}
\text{przekrój}&\operatorname{RMSE}&\Gamma_{\rm ext}\text{ vs PORT}\\
\hline
\text{multisine}&0.379\ \mathrm{mV}&94.56\%\\
\text{arrow full}&0.654\ \mathrm{mV}&95.40\%\\
\text{arrow bez ekstrapolacji}&0.387\ \mathrm{mV}&94.13\%
\end{array}
\]

`CYCLE` i `BRANCH` nie weszły do końcowego łańcucha. Wynik wspiera zachowawcze rozpoznanie gładkiej nieliniowości i potrzebnej głębokości pamięci.

Jednocześnie wybrany model jest równoważny standardowemu wielomianowemu NARX-owi z 12 opóźnieniami. Nowością nie jest ta klasa predyktora sama w sobie, lecz jawna procedura aktywnego wyboru i ablacji.

---

## 8. Wynik V4.E2 — Cascaded Tanks, kontrprzykład transferu lokalnego

Walidacja wybrała

\[
\texttt{PORT}
ightarrow\texttt{BRANCH}
ightarrow\texttt{REFINE}
\]

z medianą NRMSE

\[
0.2378,
\]

wobec

\[
0.2978
\]

dla ablacji `PORT+REFINE`.

Na oficjalnym teście:

\[
\operatorname{RMSE}(M^*)=0.7588\ \mathrm V,
\]

\[
\operatorname{RMSE}(M^{-\texttt{BRANCH}})=0.6207\ \mathrm V,
\]

stąd

\[
\boxed{
\Gamma_{\rm ext}(\texttt{BRANCH})=-22.25\%.
}
\]

Sparowany blokowy bootstrap eksploracyjny dał przedział 95%:

\[
[-37.94\%,-7.02\%].
\]

Jest to negatywna brama, nie wynik do usunięcia.

### Konsekwencja

Istnieje układ pomiarowy, dla którego operacja spełnia lokalny aktywny certyfikat walidacyjny, ale nie przenosi się na nowe środowisko wymuszenia. Zatem:

\[
\boxed{
\text{lokalna odpowiedź residualu}
\not\Rightarrow
\text{niezmienniczy typ mechanizmu}.
}
\]

Nie jest to twierdzenie o wszystkich możliwych protokołach. Jest to empiryczny kontrprzykład dla konkretnego protokołu v0.4.

---

## 9. Wynik V4.E3 — dodatnia kontrola pamięci Bouc–Wena

Wybrano

\[
\texttt{PORT}\rightarrow\texttt{CYCLE}\rightarrow\texttt{EXTEND}.
\]

Na niezależnym ziarnie testowym:

\[
\operatorname{NRMSE}(M^*)=0.2988,
\]

\[
\operatorname{NRMSE}(M^{-\texttt{CYCLE}})=0.8033,
\]

co odpowiada poprawie RMSE:

\[
\Gamma_{\rm ext}(\texttt{CYCLE})=62.80\%.
\]

Eksploracyjny przedział blokowy 95% wyniósł

\[
[54.01\%,69.84\%].
\]

Jest to mocna kontrola implementacyjna dla pamięci cyklu, lecz nie niezależny pomiar fizyczny.

---

## 10. Co v0.4 mówi o samorozpoznaniu residualu

v0.2 wykazało, że ten sam surowy residual może mieć różny typ zależnie od kontekstu relacyjnego. v0.3 dodało rozpoznanie niedostateczności gramatyki i wybór nowej operacji z biblioteki. v0.4 dodaje trzeci warunek:

> Samorozpoznanie nie jest kompletne, dopóki typ naprawy nie jest stabilny między środowiskami.

Potrzebne są zatem trzy poziomy certyfikacji:

\[
\boxed{
\text{domknięcie lokalne}
\rightarrow
\text{swoistość wobec kontroli}
\rightarrow
\text{niezmienniczość środowiskowa}.
}
\]

v0.4 przechodzi dwa pierwsze poziomy w rozwoju, ale pokazuje, że trzeci może zawieść.

---

## 11. DNA jako wybór przekroju — doprecyzowanie

W języku MRK:

- kod/DNA wybiera dopuszczalny przekrój lub lift;
- `REFINE` pogłębia ten sam atlas;
- `PORT` dołącza informację spoza aktualnego przekroju;
- `EXTEND` zwiększa pojemność pamięci;
- `BRANCH` wybiera gałąź lokalnego atlasu;
- `CYCLE` zachowuje historię obiegu.

v0.4 nie bada biologicznego DNA. Potwierdza jedynie, że w operacyjnej gramatyce **wybór przekroju** jest odrębny od pamięci, portu i zmiany struktury.

---

## 12. Status twierdzeń i roszczeń

| Element | Status |
|---|---|
| izolacja ogona testowego | dokładne twierdzenie + certyfikat 0.0 |
| definicja aktywnego podpisu | dokładna w protokole |
| warunkowa swoistość matched control | twierdzenie warunkowe |
| Silverbox: transfer `REFINE+EXTEND` | empiryczny PASS na jednym układzie pomiarowym |
| Cascaded Tanks: transfer `BRANCH` | empiryczny FAIL |
| Bouc–Wen: transfer `CYCLE` | syntetyczna kontrola dodatnia PASS |
| uniwersalna typologia residualu | niewykazana |
| unikalna fizyczna interpretacja operacji | niewykazana |
| zewnętrzna prerejestracja/blind administration | niewykonana |

---

## 13. Nowe proof obligations po v0.4

### PO-V4.1 — stabilność między środowiskami

Operacja powinna zostać przyjęta tylko wtedy, gdy jej zysk zachowuje znak i minimalny margines w wielu rozłącznych środowiskach treningowych.

### PO-V4.2 — rozdzielenie mechanizmu od pokrycia aktywacji

Należy kontrolować, czy częstość aktywacji cech operacji na środowiskach rozwojowych pokrywa przyszły zakres testowy, bez oglądania testu.

### PO-V4.3 — kara za wariancję łańcucha

Kryterium powinno uwzględniać nie tylko medianę zysku, lecz również jego dyspersję i najgorsze środowisko:

\[
J(a)=\operatorname{median}G_e(a)
-\lambda\operatorname{MAD}G_e(a)
-\mu\max_e[-G_e(a)]_+.
\]

### PO-V4.4 — nowy, nietknięty benchmark

Po zaprojektowaniu powyższych reguł potrzebny jest kolejny publiczny układ pomiarowy, którego test nie został jeszcze oglądnięty.

---

## 14. Werdykt formalno-empiryczny

\[
\boxed{
\texttt{PARTIAL\_PASS\_MECHANISM\_TRANSFER\_WITH\_EXTERNAL\_LIMITATIONS}
}
\]

v0.4 nie zamyka teorii. Zamyka ważniejszą bramę metodologiczną: pokazuje zarówno rzeczywisty transfer, jak i miejsce, w którym obecna definicja samorozpoznania residualu jest za słaba.
