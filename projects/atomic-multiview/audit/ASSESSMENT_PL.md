# Ocena naukowa: wieloperspektywowa tożsamość atomów

## Właściwa interpretacja

Model dopasowuje anonimowe rekordy tego samego pierwiastka pomiędzy reprezentacjami fizykochemicznymi. Korzysta z nieliniowych dekoderów i kosztu wzajemnego przejścia, po czym wykonuje przypisanie jeden-do-jednego. W tabeli źródłowej są 93 rekordy; podział obejmuje 55 rozwojowych, 18 walidacyjnych i 20 końcowych.

Konfiguracja elektronowa jest wejściem, a obok niej pojawiają się znane własności fizykochemiczne. Dlatego rezultat nie jest wyprowadzeniem powłok elektronowych ani atomu z samej relacyjności. Ma potencjał jako metoda dopasowania danych wieloperspektywowych.

## Odtworzone wyniki

Przy zamrożonych hiperparametrach ponowny fit dekoderów daje dokładność wzajemnego przypisania 65%, 70% i 55% dla trzech par widoków, średnio 63,33%. Jednokierunkowe koszty dają odpowiednio 65%, 45% i 45%. Aktualny runner sprawdza skrót protokołu, ponownie buduje widoki z części dopasowania i oblicza holdout. Nie powtarza selekcji hiperparametrów ani pełnego shuffle/shell audit.

Dodatkowa wcześniejsza prosta kontrola liniowa Ridge z alpha=10 uzyskała 25%, 30%, 25% na tym konkretnym podziale. Jest to użyteczny punkt odniesienia, ale nie zastępuje porównania do silnych metod z jednakowo starannym doborem parametrów. Jej zapis pozostaje w `historical_atomic_linear_baseline.json`.

## Granice i następny krok

Holdout ma tylko 20 pozycji, a cechy części widoków nie są całkowicie niezależne. Nie ustalono nowości względem wieloperspektywowego dopasowania i uczenia reprezentacji. Warto przeprowadzić powtarzane podziały, leave-period-out, kontrolę braków i szumu, a także CCA/PLS/Ridge z porównywalnym budżetem selekcji. Należy traktować rozpoznanie tożsamości i odkrycie prawa fizycznego jako różne twierdzenia.

Źródło: `../source/v026d/`; aktualne metryki: `../verification/holdout_pairwise_identity.csv` i `../verification/latest.json`.
