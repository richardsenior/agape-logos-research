# 8. Następny moduł — MRK v0.8B

## Proponowana nazwa

**MRK v0.8B — measured relational-lift discovery and dark-bridge certification**

## 8.1. Pytanie

Czy można odkryć operator relacyjny na development, zamrozić go przed holdoutem, a następnie wykazać, że utworzone przez niego piętro jest konieczne na innym środowisku lub urządzeniu?

## 8.2. Biblioteka pierwotnych relacji

Zamiast jednego `R` należy dopuścić małą, jawną bibliotekę:

- suma i zorientowana różnica sąsiadów;
- lokalny iloczyn i energia różnicowa;
- względna faza/Hilbert pair;
- prąd cyklu;
- transport pamięć–wyobraźnia;
- kompozycje głębokości 1–2 z ograniczonym budżetem.

Biblioteka musi być zamrożona przed testem, a złożoność operatora karana osobno od liczby osi.

## 8.3. Dwie warstwy MDL

\[
\operatorname{score}
=
L
+\lambda_RK(\mathcal R)
+\lambda_A r.
\]

Pierwsza kara dotyczy złożoności liftu, druga krotności piętra. Pozwoli to uniknąć sytuacji, w której złożony operator produkuje łatwo dopasowywalną, lecz niepotrzebną oś.

## 8.4. Protokół

1. Discovery operatora wyłącznie na development jednego systemu.
2. Confirmation na odmiennym środowisku tego systemu.
3. Zamrożenie operatora, głębokości i rank certifiera.
4. Transfer na niewidziany plik lub drugi system.
5. Kontrole: losowy operator, topology-destroyed, matched parameter count, linear/polynomial/Koopman/SINDy-like baseline.
6. Continuous free-run jako bramka wymagana.
7. Jawna abstencja, gdy różne operatory są nierozróżnialne.

## 8.5. Dark bridge

Dla kompozycji

\[
\mathcal R_2\circ\mathcal R_1
\]

należy porównać:

- pełną kompozycję;
- samą `R2`;
- kompozycję z losowym `R1`;
- kompozycję z takim samym budżetem bez cyklicznego porządku.

Dopiero przewaga pełnej kompozycji może certyfikować, że ciemny etap pośredni wykonuje realną pracę.

## 8.6. Kryterium sukcesu

Nie wystarczy znaleźć dodatni wynik na Cascaded Tanks. Sukces wymaga co najmniej jednego operatora, który:

- przechodzi wszystkie środowiska development;
- przewyższa matched-random;
- ma topology margin;
- zachowuje dodatni continuous free-run;
- transferuje się na niewidziany warunek bez ponownego wyboru;
- ma każdą oś z osobnym witness konieczności.

## 8.7. Kryterium negatywne

Jeżeli żadna mała kompozycja nie przechodzi, wynik powinien pozostać `NO_DISCOVERED_LIFT`, a nie prowadzić do rozszerzania biblioteki po obejrzeniu holdoutu.
