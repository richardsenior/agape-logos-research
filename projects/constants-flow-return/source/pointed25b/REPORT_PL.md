# MRK v0.25B — Pointed 3+1 Flow–Return–Minimal LIFT

## Wynik główny

- `PASS_COMMON_3PLUS1_KERNEL`
- `PASS_FLOW_RETURN_COUPLING`
- `PASS_ENDOGENOUS_GOLDEN_LIFT`
- `CONDITIONAL_ON_FROZEN_MINIMALITY_AXIOMS`
- `NO_PHYSICAL_CLAIM`

Bramka wybrała bez dostępu kernela do nazwanych stałych operator:

\\[
T=\\begin{pmatrix}1&1\\\\1&0\\end{pmatrix}
=\\begin{pmatrix}1&1\\\\1&0\\end{pmatrix}.
\\]

Audytor dopiero po zamrożeniu kernela rozpoznał dominujący stosunek projektowy:

\\[
\\widehat\\lambda=1.618033988749859,
\\qquad
|\\widehat\\lambda-\\varphi|=3.597e-14.
\\]

Podział nowej całości:

\\[
H/C=0.618033988749909,
\\qquad
R/C=0.381966011250091,
\\qquad
H/C+R/C=1.000000000000000.
\\]

## 1. Co dokładnie zostało wyprowadzone

Przeszukiwano prawa:

\\[
T_{a,b}=\\begin{pmatrix}a&b\\\\1&0\\end{pmatrix},
\\qquad a,b\\in\\mathbb N_0.
\\]

Kryteria były zamrożone przed audytem liczbowym:

1. nowa całość musi zawierać aktualną całość i poprzedni residual/carry, więc `a>=1`, `b>=1`;
2. readback ma być dokładny na atomach całkowitych, więc `|det T|=1`;
3. ponieważ `det T=-b`, exact readback wymusza `b=1`;
4. zakaz nadmiarowego kopiowania wybiera najmniejszą masę syntezy `a+b`, więc `a=1`.

To nie jest dopasowanie do wartości `φ`. Jest to ogólne rozumowanie dla całej rodziny, a enumeracja pełni rolę audytu implementacji. W zakresie treningowym `0…8` oraz odłożonym `0…64` zwycięzca był pojedynczy. W szerszej kontroli wszystkich nieujemnych macierzy 2×2 o elementach `0…5` wyliczono 1296 macierzy; legalnych było 5, a minimalny zwycięzca ponownie był jeden.

Wielomian charakterystyczny wybranego operatora:

\\[
\\lambda^2-\\lambda-1=0.
\\]

Nazwa „złota proporcja” pojawia się wyłącznie w audytorze jako etykieta dodatniego pierwiastka.

## 2. Połączenie FLOW, RETURN i LIFT

Kernel używa jednego lokalnego mechanizmu składania:

- sektor skalarny: `(1+1/n)^n`;
- sektor zwarty: krok Cayleya w algebrze `J²=-I`, bez funkcji trygonometrycznych;
- pełny powrót: rozpoznany przez słowo zdarzeń `A_down, B_down, A_up, B_up`;
- dopiero pełny powrót emituje jeden carry;
- carry wraz z zachowaną całością zasila dwuslotowy LIFT.

Dla poziomu refinowania `5`:

- `FLOW = 2.676990129378`;
- `RETURN/2 = 3.141848291767`;
- `LIFT ratio = 1.619047619048`.

Dla odłożonego poziomu `13`:

- `FLOW = 2.718115936266`, błąd audytora `1.659e-04`;
- `RETURN/2 = 3.141592657491`, błąd audytora `3.901e-09`;
- `LIFT ratio = 1.618034447822`, błąd audytora `4.591e-07`.

Każdy kanał ma inny rząd zbieżności. Wspólny indeks nie oznacza równej liczby cyfr, lecz jeden budżet refinowania, jeden port powrotu i jedną decyzję o LIFT.

## 3. Pamięć 3+1

W runtime pozostają trzy miejsca pamięci względem jednej perspektywy:

\\[
\\mathfrak X=(\\mathsf P\mid M^\\Omega,M^{own},M^{rel}).
\\]

Bramka sprawdziła routing `OWN / REL / SHARED / UNKNOWN` oraz zmianę roli:

\\[
M^{rel}_{AB}\\xrightarrow{LIFT}M^{own}_{C_{AB}}.
\\]

Oznacza to, że ślad należący do relacji dwóch centrów może stać się pamięcią własną nowego centrum relacji. Nie jest dodawany czwarty magazyn.

## 4. Refinowanie i readback

Dla bloków o szerokościach `2,3,5,8,13` sprawdzono dokładny diagram:

\\[
P\\,T_{fine}=T_{coarse}\\,P.
\\]

Residual wszystkich mostów był równy zero. Lokalny sektor przepływu ma natomiast jawny, malejący residual między kolejnymi rozdzielczościami; nie jest on ukrywany przez przepisanie historii.

## 5. Kontrole i ablacje

- **Bez poprzedniego slotu** dwa stany `(5,2)` i `(5,3)` stają się nierozróżnialne dla prawa pamięciowego zerowego rzędu, lecz wybrany LIFT daje różne przyszłości.
- **Bez minimalności** pozostaje cała rodzina `T_(a,1)`; złota nie jest wtedy wybrana.
- **Duplikacja aktualnej całości** przez `(2,1)` lub `(4,1)` zachowuje readback, ale zwiększa masę syntezy.
- **Duplikacja carry** przez `(1,2)` niszczy unimodularny readback.
- **Współczynniki ciągłe** mogą tworzyć dowolne stosunki, lecz nie zachowują dokładnego rachunku atomów.
- **Pamięć trzeciego rzędu** nie pokonała kosztu dwuslotowego; albo używa dodatkowego slotu, albo staje się osobliwa.
- **LIFT na każdym przecięciu zera** wyprodukowałby 4.0 razy za dużo carry. Pełny winding jest konieczną bramką.
- **Zmiana chartu** przez zamianę obu slotów daje operator sprzężony, który po powrocie do pierwotnego chartu odtwarza dokładnie ten sam LIFT.
- **Losowe dodatnie nasiona**: 128 odłożonych par, głębokość 36; maksymalny błąd stosunku projektowego `5.329e-15`.

## 6. Audyt czystości

Przeskanowano 7 plików kernela. Liczba naruszeń:

```text
0
```

W `mrk_core` nie występują nazwane stałe, docelowe wartości liczbowe, funkcje trygonometryczne, funkcja wykładnicza, pierwiastek konstruujący wynik, nazwane ciągi rekurencyjne ani strumienie cyfr. Nazwy i wartości referencyjne występują dopiero w `audit/`.

## 7. Co oznacza PASS, a czego nie oznacza

Bramka potwierdza twierdzenie warunkowe:

> Jeżeli domknięty winding przekazuje dokładnie jedną zachowaną całość i dokładnie jeden nieredukowalny carry, a LIFT ma dwuslotową pamięć, nie gubi atomów, pozwala na dokładny readback i nie kopiuje źródeł nadmiarowo, wtedy minimalny operator jest jednoznaczny, a jego dominujący niezmiennik audytor rozpoznaje jako `φ`.

Bramka **nie wykazała jeszcze**, że każda domena fizyczna musi spełniać te aksjomaty ani że surowa dynamika sama zawsze wybiera dokładnie jeden carry. To pozostaje najważniejszym otwartym miejscem.

## 8. Najważniejszy nowy obraz

\\[
\\boxed{
\\text{FLOW składa lokalną zmianę}
\\;\\to\\;
\\text{RETURN zamyka winding}
\\;\\to\\;
\\text{jeden carry zachowuje niedomkniętą różnicę}
\\;\\to\\;
\\text{minimalny LIFT rodzi złoty stosunek skali}
}
\\]

Dlatego `e`, `π` i `φ` nie są trzema wpisanymi parametrami. Są trzema odczytami jednego cyklu konstytucyjnego:

\\[
\\mathrm{FLOW}\\to\\mathrm{RETURN}\\to\\mathrm{LIFT}.
\\]

## 9. Następna właściwa bramka

`v0.25C` powinna usunąć ostatnie istotne założenie: nie podawać kernelowi, że carry ma krotność jeden. Należy pozwolić surowej relacji FLOW–RETURN wytwarzać `0,1,2,…` kandydackich residuali i sprawdzić, czy minimalna pamięć predykcyjna, exact readback oraz stabilność na odłożonych chartach same wybiorą jedną nieredukowalną różnicę.

Dopiero taki wynik pokazałby, że złoty LIFT nie tylko jest jedyną minimalną konsekwencją jednego carry, lecz że sama dynamika MRK wybiera jego krotność.
