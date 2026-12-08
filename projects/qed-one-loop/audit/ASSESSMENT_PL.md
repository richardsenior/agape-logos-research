# Ocena naukowa: benchmark jednopętlowy QED

## Zachowany zakres

To demonstrator bezpośredniej kwadratury standardowego jednopętlowego vertexu fermion–foton z regulatorem masy fotonu i Pauli–Villarsa. Używa jawnie zadanej algebry Diraca, QED i ośmiotensorowej bazy poprzecznej. Nie jest wyprowadzeniem elektrodynamiki kwantowej z abstrakcyjnej pamięci.

Bieżąca kontrola ponownie liczy całkę dla 38 016 punktów oraz most do współrzędnych czterech kotwic. Residual pełnej tożsamości Warda jest rzędu 10^−16, poprzeczności około 3,93·10^−11, a względny błąd rekonstrukcji tensora około 2,07·10^−7. Małe residuale wskazują spójność implementacji przy danym regulatorze i kwadraturze; nie są dowodem pełnej granicy usuwania regulatorów.

## Co oznacza ranga

Pełna przestrzeń tensorów ma rangę 8. Po odrzuceniu informacji diagonalnej projekcja transferowa ma rangę 7; dołączenie kanału diagonalnego odzyskuje 8. To rezultat projekcji znanej przestrzeni, nie odkrycie nowej liczby fizycznych stopni swobody. Aktualny runner sprawdza także cztery zmiany bazy.

## Negatywny wynik warstwy zeta

Zachowany holdout nie potwierdza uprzywilejowania kanonicznej kolejności zer zeta dla przewidywania naturalnych warstw. W źródłowej kampanii kanoniczne przypisanie wypada gorzej niż natywne i kontrolne. Ta porażka jest użytecznym ograniczeniem hipotezy, dlatego pozostaje w pakiecie. Domyślna kontrola nie powtarza całej kampanii zeta ani serii zbieżności i regulatorów.

Duży ZIP w `upstream/` jest wymagany przez historyczny pełny gate do obliczenia skrótu świadectwa środowiska; nie jest instalowaną biblioteką. Jego licencja pozostaje źródłowa. Dalszy rozwój powinien obejmować porównanie do niezależnej implementacji i wyniku analitycznego przed formułowaniem nowych twierdzeń fizycznych.

Źródła i pełne historyczne wyniki: `../source/v06/`. Świeże obliczenia: `../verification/one_loop_recompute.json`, `../verification/latest.json`.
