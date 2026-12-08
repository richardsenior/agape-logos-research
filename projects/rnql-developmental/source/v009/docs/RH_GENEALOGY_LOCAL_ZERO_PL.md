# Od siatki 12×12 i zero-cell RH do lokalnego zera relacji

## 1. Co zostało odziedziczone

Wczesna gałąź Hilbert–Pólya używała siatki `12×12` i helikalnego readoutu. Była ważna jako wizualny i spektralny prototyp, ale geometria obserwatora, rodzice i generatory były statycznie podane. Nie uczyła ona własnej sekcji zerowej z ruchu.

Późniejszy tor RH rozwinął pojęcie `zero-cell` znacznie dalej. K12 odróżnił lokalne `value-zero` od pełnego descriptora pamiętającego pozycję, offset poprzeczny, czas skompilowany, frame, counting, reflection, readback, energię i status witnessu. To kluczowa lekcja: zero nie jest tylko wartością funkcji.

K19 dodał `no-relabel law`: długie przebywanie, pochodna albo powtarzalność nie mogą zostać nazwane osią terminalną. Trzeba zbudować nowy descriptor i ponownie przejść wszystkie testy.

K43 i K44 sformułowały zero-debt fiber oraz confluence. „Zero” jest legalne tylko wtedy, gdy wszystkie kanały długu zostały rozładowane i wynik nie zależy od drogi redukcji.

K50 zabezpieczył konstrukcję przed tautologią: terminalny imprint nie może zawierać `P_lock=0` w swojej definicji, jeśli dopiero ma prowadzić do `P_lock=0`.

K160 pokazał, że return na powierzchni może być kompozycją kilku operacji nad wspólnym complement core, a nie jedną pierwotną strzałką.

Lokalna geometria studni Morse'a i exact wall margins dostarczyły jeszcze jednego elementu: dobry lokalny punkt odniesienia powinien być poprzeczny i posiadać dodatni margines stabilności.

## 2. Co v0.9 robi inaczej

W v0.9 każda relacja ruchowa ma własną ramę. Nie istnieje wspólny przestrzenny punkt spoczynku.

Dla jednego epizodu wyznaczamy:

\[
E_k=\|\Delta u_k\|_\infty^2
\]

oraz jedyny indeks, w którym:

\[
E_k-E_{k-1}>0,
\qquad
E_{k+1}-E_k<0.
\]

Ten indeks jest lokalną sekcją zerową, bo prąd energii przechodzi przez zero poprzecznie. Sekcja posiada:

- własny tick;
- własne położenie;
- kierunek styczny;
- prąd wejściowy i wyjściowy;
- dodatni margines;
- hash lokalnej ramy.

Każdy z 181 epizodów otrzymał inne położenie sekcji zerowej. Globalna translacja wszystkich ruchów zmieniła położenia, lecz nie zmieniła krzywizny, marginesów ani tokenów działań.

## 3. Czy każda jednostka ma „własne zero”?

W tej konstrukcji: tak, jako lokalną definicję ramy. Nie jest to jednak jeszcze twierdzenie o całej przyrodzie.

Najlepsza formalizacja intuicji brzmi:

> Minimalna relacja może posiadać własną sekcję referencyjną wyznaczoną nie absolutnym położeniem, lecz poprzecznym przełamaniem lokalnego bilansu. Różne relacje mają różne sekcje, lecz wszystkie sekcje spełniają ten sam kontrakt.

Wspólne jest prawo wyboru zera. Względna jest jego lokalizacja.

## 4. Czego nie wolno z tego wyciągnąć

- Lokalna sekcja zerowa v0.9 nie jest zerem `ξ(s)`.
- Jej dodatni margines nie jest `P_lock`.
- Rozszczepienie włókna nie dowodzi RH.
- Sukces syntetyczny nie dowodzi, że wszystkie cząstki, atomy albo pojęcia językowe organizują się przez dokładnie ten sam sygnał energii.

Wartość naukowa polega na przeniesieniu rygorystycznych zasad RH — descriptor zamiast etykiety, no-relabel, zero-debt, confluence i anty-tautologia — do wykonywalnego learnera.
