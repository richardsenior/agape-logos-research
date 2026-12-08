# DNA encoding in RHD

## Status tej sekcji

Ta sekcja opisuje **interpretację matematyczną**, którą da się już uzasadnić na gruncie obecnego formalizmu RHD. Nie jest to jeszcze model biochemii DNA ani pełna teoria ekspresji genów. To, co da się dziś powiedzieć uczciwie, jest następujące:

1. W RHD podstawowym obiektem jest **historia / trajektoria**, nie punkt. Surowa historia jest kodowana przez operator przejść `B`, a obserwacja przez zestawienie historii z odbiciem `J`, co prowadzi do operatora obserwacyjnego i osi `1/2`. fileciteturn3file9turn2file15
2. W kodzie projektu istnieje już jawna warstwa „DNA-like”: ciąg znaków steruje wyborem lokalnych kanałów / płaszczyzn i przez to wpływa na budowę operatora. Funkcje `dna_from_aufbau`, `plane_sequence_from_dna` i `build_stack_from_genes` pokazują, że łańcuch znaków może być traktowany jako dyskretna gramatyka lokalnych przejść i faz. fileciteturn2file6turn2file7turn3file13
3. Dlatego najbardziej naturalna interpretacja jest taka: **DNA w RHD nie jest statycznym rysunkiem gotowego obiektu, tylko zwartym kodem dopuszczalnych domknięć historii**.

## 1. Punkt wyjścia: historia, odbicie, obserwacja

W RHD historia jest budowana jako trajektoria słów / lokalnych stanów, następnie z tych trajektorii powstaje graf oraz operator przejść i śladów. Wprost w kodzie pojawiają się konstrukcje `build_word_trajectory`, `build_word_graph_data` i `transfer_operators`, czyli ścieżka

\[
\text{lokalne stany} \to \text{trajektorie} \to \text{graf historii} \to B.
\]

fileciteturn3file4

Obserwacja nie jest osobnym „odczytem po fakcie”, ale operacją relacyjną między historią i jej odbiciem. W języku roboczym programu RH zapisaliśmy to jako

\[
K = \mathcal O(B)=\frac12\big[(B-JBJ)+(B^\dagger-JB^\dagger J)\big],
\]

oraz

\[
H=\frac12(I+K), \qquad JHJ=I-H.
\]

To właśnie nadaje operatorowi centralną oś `1/2` i wybiera część relacyjną historii. fileciteturn2file9turn2file15turn2file14

Ta sama logika przenosi się naturalnie na interpretację DNA: **to, co ma zostać zapisane, musi przejść test zgodności lokalnej, komplementarnej i fazowej**.

## 2. Robocza definicja DNA w RHD

Najkrótsza sensowna definicja brzmi:

\[
\boxed{\text{DNA} = \text{dyskretna gramatyka dopuszczalnych historii relacyjnych}.}
\]

Nie jest to jeszcze definicja chemiczna. To definicja strukturalna.

W tym ujęciu DNA koduje cztery rzeczy:

1. **alfabet lokalnych stanów**,
2. **reguły przejść lokalnych**,
3. **regułę komplementarności**,
4. **warunki domknięcia i stabilności większych pętli**.

Formalnie można to zapisać jako czwórkę

\[
\mathcal D_{\rm DNA}=(\Sigma, J_{\rm DNA}, \mathcal R, \mathcal C),
\]

gdzie:
- `Σ` jest alfabetem lokalnych symboli,
- `J_DNA` jest operacją komplementu,
- `𝓡` jest zbiorem dopuszczalnych przejść lokalnych,
- `𝓒` jest zbiorem warunków domknięcia i stabilności.

## 3. Dlaczego ta interpretacja jest zgodna z kodem

W istniejącym kodzie projektu ciąg „DNA” już steruje konstrukcją operatora.

### 3.1. Ciąg znaków jako źródło lokalnych liter / stanów

Funkcja `dna_from_aufbau(Z)` produkuje ciąg nad alfabetem `A,C,G,T`, a następnie `plane_sequence_from_dna(dna, T)` zamienia ten ciąg na sekwencję wyboru płaszczyzn / kanałów `bright`, `dark`, `bridge`. To jest dokładnie przykład tego, że ciąg liter nie jest tu biernym opisem, tylko **steruje lokalnym rozwijaniem dynamiki**. fileciteturn2file6turn2file7

### 3.2. Geny aktywne jako lokalne instrukcje wzrostu operatora

W gałęzi MRK funkcja `build_stack_from_genes(...)` buduje cały stos operatorów z sekwencji aktywnych genów; okna, fazy, głębokości i sprzężenia są wybierane na podstawie tej sekwencji. To wspiera interpretację, że DNA jest **lokalną gramatyką wzrostu historii**, a nie tabelą gotowych obiektów. fileciteturn3file13turn3file1

### 3.3. Faza i komplement są już obecne w formalizmie

W modelu RHD historia nie istnieje sama: jest liczona razem z odbiciem i z fazą. W testach mostowych pojawiają się zarówno fazy na krawędziach, jak i dokładna symetria mini-HP wokół `1/2`. To pozwala czytać DNA jako kod, który nie tylko mówi „co po czym”, ale także „w jakiej orientacji / fazie i z jakim komplementem”. fileciteturn3file12turn2file15

## 4. Sekwencja i jej komplement

Najbardziej naturalna interpretacja matematyczna jest komplementarna. Jeśli

\[
\Sigma=\{A,C,G,T\},
\]

a komplement jest dany przez

\[
J_{\rm DNA}(A)=T,\quad J_{\rm DNA}(T)=A,\quad J_{\rm DNA}(C)=G,\quad J_{\rm DNA}(G)=C,
\]

to dla sekwencji

\[
w=(x_1,\dots,x_n)
\]

definiujemy sekwencję komplementarną jako

\[
J(w)=\big(J_{\rm DNA}(x_n),\dots,J_{\rm DNA}(x_1)\big).
\]

To jest dokładny biologiczno-relacyjny odpowiednik pary

\[
(\gamma, J\gamma)
\]

z RHD. Znaczenie nie siedzi w pojedynczym słowie `w`, tylko w klasie zgodności

\[
[w]=\{w, J(w)\}.
\]

W tym sensie DNA jest naturalnym przykładem tego samego schematu, który w RHD opisuje historię i jej łoże.

## 5. Domknięcie historii jako odpowiednik ekspresji

W języku RHD obiekt powstaje dopiero wtedy, gdy historia:

1. domyka się geometrycznie,
2. domyka się fazowo,
3. wiąże się koherentnie z komplementem,
4. jest prymitywna, a nie tylko iteracją krótszego modu. fileciteturn3file6turn3file10turn3file11

To sugeruje naturalną interpretację biologiczną:

\[
\boxed{\text{ekspresja} = \text{realizacja tylko tych lokalnych instrukcji, które prowadzą do stabilnego domknięcia}.}
\]

W takim obrazie DNA nie „opisuje fenotypu” wprost. DNA opisuje **reguły dopuszczalnego wzrostu**, a fenotyp jest hierarchią stabilnych domknięć wygenerowanych przez te reguły.

## 6. Proponowany formalizm roboczy

Matematycznie można to zapisać tak.

Niech `Σ` będzie alfabetem lokalnych symboli. Niech `𝓖_DNA` będzie skierowanym grafem lokalnych przejść, którego:

- wierzchołkami są słowa długości `k`,
- krawędziami są dopuszczalne rozszerzenia o jeden symbol,
- odwzorowanie `J_DNA` działa jako komplement i odwrócenie.

Wtedy DNA definiuje operator przejść

\[
B_{\rm DNA}: \ell^2(\Gamma_{\rm DNA}) \to \ell^2(\Gamma_{\rm DNA}),
\]

gdzie `Γ_DNA` jest przestrzenią dopuszczalnych historii wygenerowanych przez gramatykę DNA.

Na tej przestrzeni definiujemy obserwacyjną projekcję RHD:

\[
K_{\rm DNA}=\frac12\Big[(B_{\rm DNA}-J B_{\rm DNA}J)+(B_{\rm DNA}^\dagger-J B_{\rm DNA}^\dagger J)\Big].
\]

Wtedy stabilne „biologiczne” zdarzenia to te stany `ψ`, dla których

\[
\|K_{\rm DNA} \psi\|^2 > 0,
\]

a pełne, trwałe obiekty odpowiadają prymitywnym, fazowo domkniętym cyklom na `Γ_DNA`.

To jest już matematyczne rzutowanie, nie tylko metafora.

## 7. Co można twierdzić uczciwie już teraz

Na obecnym etapie formalizmu można bronić następujących tez:

### T1. DNA jest naturalnym przykładem komplementarnej pamięci historii

RHD od początku wymaga pary: historia + komplement. DNA ma dokładnie taką strukturę w swojej najbardziej podstawowej postaci. To jest interpretacja dobrze zgodna z logiką modelu. fileciteturn3file9turn2file6

### T2. DNA działa jak gramatyka wzrostu, nie jak statyczny blueprint

Kod projektu już używa sekwencji DNA-like do sterowania wyborem kanałów, okien, faz i aktywnych genów. To wspiera tezę, że DNA najlepiej czytać jako **lokalny selektor dopuszczalnych przejść**, a nie katalog gotowych kształtów. fileciteturn2file6turn3file13

### T3. Stabilny obiekt biologiczny powinien odpowiadać stabilnemu cyklowi relacyjnemu

To nie jest jeszcze wynik biologii molekularnej, ale naturalna konsekwencja RHD: jeśli obiekt w ogóle ma być trwały, musi być realizacją historii, która domyka się z komplementem i fazą. fileciteturn3file6turn2file14

## 8. Czego nie możemy jeszcze twierdzić

Tu trzeba być bardzo ostrożnym.

Na obecnym etapie **nie** mamy jeszcze podstaw, by twierdzić, że RHD wyprowadza:

1. rzeczywistą kinetykę biochemiczną DNA,
2. kod genetyczny w sensie biologii molekularnej,
3. szczegółową ekspresję genów, transkrypcję i translację,
4. pełną embriogenezę czy morfogenezę.

Mamy tylko mocniejszą, ale skromniejszą tezę:

\[
\boxed{\text{DNA można interpretować jako komplementarną, dyskretną gramatykę stabilnych domknięć historii.}}
\]

To jest zgodne z matematyką modelu i z tym, jak sekwencje DNA-like są już używane w kodzie.

## 9. Najkrótszy wniosek

Najbardziej zwarta wersja tej sekcji brzmi:

\[
\boxed{
\text{W RHD DNA nie jest statycznym planem obiektu, lecz zwartym kodem lokalnych reguł,}
\text{według których historia może wiązać się z komplementem, domykać i utrwalać w pamięci.}
}
\]

To jest to, co dziś da się powiedzieć uczciwie i matematycznie spójnie.
