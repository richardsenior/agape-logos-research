# Następna bramka v0.25C

## Nazwa robocza

`MRK_RAW_RELATIONAL_CARRY_MULTIPLICITY_SELECTION_AND_SCALE_LAW_BIRTH_v0.25C`

## Cel

Usunąć założenie, że pełny winding wytwarza dokładnie jeden nieredukowalny carry.

## Protokół

1. Niech surowa relacja FLOW–RETURN może wytworzyć `k=0,1,2,…` niezależnych residuali.
2. Każdy residual musi mieć osobny świadek wpływu na przyszłość.
3. Minimalizacja pamięci nie może łączyć residuali, które prowadzą do różnych przyszłości.
4. Porównać prawa:

\[
s_{L+1}=a s_L + k s_{L-1}
\]

bez podawania wartości docelowej.
5. Selekcja ma używać:
   - predictive sufficiency;
   - exact readback;
   - stabilności po rechartingu;
   - holdoutu głębokości i domeny;
   - kary za liczbę nieredukowalnych kanałów.
6. Dopiero po zamrożeniu audytor sprawdza widmo wybranego prawa.

## Mocny sukces

`k=1` zostaje wybrane dlatego, że:

- `k=0` traci przyszłość;
- `k>1` zawiera residuale redundantne albo rozdzielalne;
- jeden kanał jest minimalny, ale nadal predykcyjnie wystarczający;
- wybór przenosi się na niewidziane charty i perturbacje.

## Wynik negatywny

Jeżeli surowa dynamika stabilnie wymaga `k>1` albo wybór zależy od domeny, pozostawiamy rodzinę średnich metalicznych jako ogólny operator skali, a złotą traktujemy jako przypadek jednocarry’owy, nie uniwersalny.
