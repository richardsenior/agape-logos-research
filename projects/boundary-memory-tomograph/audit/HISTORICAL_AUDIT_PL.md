# Tomograf v0.29J — niezależna kontrola 15 listopada 2026

## Werdykt

Odtwarzalne rozpoznawanie par i makrogrup na ograniczonej rodzinie syntetycznej; globalny certyfikat relacji pochodnej ma poważną zależność od numeracji anonimowych portów. Potencjalnie wartościowy prototyp active system identification, lecz wynik31/31 nie uzasadnia jeszcze metody niezależnej od ukrytej bazy ani wykazanej nowości naukowej.

## Zakres

Przeczytano README_PL.md, REPORT_PL.md, evaluate_blind_challenge.py, tomograph_core.py, boundary_oracle.py, generate_blind_challenge.py, unblind_score.py, run_additional_audits.py, run_gate.py. Wykonano evaluate(...,write_outputs=False) bez zmiany źródeł i pierwotnych wyników. Nowe pliki tylko w niniejszym katalogu. Kod sterujący: ../tomograph_audit_runner.py.

## Wyniki wykonane teraz

| Warunek | Klasy | Mikropary | Makrogrupy |
|---|---:|---:|---:|
| Oryginalny zestaw, szum0.25% |31/31|27/27|27/27|
| Oryginalny zestaw, bez szumu |31/31|27/27|27/27|
| Nowy szum, offset17791,0.25% |31/31|27/27|27/27|
| Nowy szum, offset28463,0.25% |31/31|27/27|27/27|
| Nowy szum1%,offset17791 |29/31|27/27|27/27|
| Nowy szum2%,offset17791 |11/31|27/27|27/27|
| Nowy seed generatora2026111501,0.25% |31/31|27/27|27/27|
| Nowy seed generatora2026111502,0.25% |31/31|27/27|27/27|
| Sama permutacja portów, bez szumu |10/31|27/27|27/27|
| Sama permutacja portów,0.25% |10/31|27/27|27/27|

Nowe seedy generatora zmieniają przede wszystkim małe perturbacje amplitud, identyfikatory i część kontroli niestabilnych; nie tworzą niezależnej nowej rodziny fizycznych układów ani nowych reguł świata.

## Porażka niezmienniczości etykiet

Zmieniono wyłącznie numerację portów. Mapa nowy indeks→stary: [3,0,6,1,7,4,2,5]. Tę samą permutację zastosowano do osi wejścia i wyjścia, indeksu zacisku oraz etykiet prawdziwych par i makrogrup. Wszystkie macierze po odwrotnej permutacji są dokładnie równe oryginałom (maksymalny błąd0). To ten sam układ w innych nazwach kanałów.

Wszystkie20 prawdziwych COHERENT_DERIVATIVE_BRAID zostało teraz nazwanych IDENTITY_EXCHANGE. Jedna SINGLE_FAMILY_COLLAPSE stała się NO_STABLE_GLOBAL_MODE. Rozpoznawanie par i makrogrup pozostało27/27.

Przyczyna widoczna w kodzie: pair_basis wybiera znak różnicy jako e_i-e_j dla i<j. macro_role_matrix sumuje te różnice bez ustalenia ich względnych orientacji z danych. Generator używa tej samej konwencji przez pair_basis/hierarchy_basis, dlatego zestaw bazowy ma zgodną ukrytą orientację. Permutacja portów może odwrócić znak jednej pary, a wtedy rzeczywisty tryb sumowy przechodzi w pomijany tryb różnicowy między parami. To współdopasowanie generatora i rozpoznawacza, nie odczyt TRUTH podczas wnioskowania.

## Kontrola przecieku i ograniczenia metodologiczne

- Evaluator nie czyta TRUTH.json ani macierzy bazowych wprost. Korzysta z oracle.impulse i publicznych pól; truth służy późniejszemu scoringowi. Proceduralna ślepota w tym sensie jest zachowana.
- Seed jest deterministycznie wyprowadzony z hasha evaluator bundle. Commitment zapewnia odtwarzalność, ale sam nie dowodzi braku adaptacji rodziny generatora do metody podczas projektowania.
- Struktura8→4 pary→2 rodziny, skale2/4/6, role +/- oraz klasa2×2 oscylacyjna są zaszyte w algorytmie. Nieznane są konkretne etykiety, nie ogólna klasa struktury.
- W intervention_selected_world generator jawnie dodaje ślady zacisku wzdłuż prawdziwego partnera i makropartnera. Tomograf sprawnie je odczytuje, ale nie wykazano pochodzenia tego oracle z jednego niezależnie skonstruowanego systemu fizycznego.
- Pojedynczy lag jest celowo nieinformatywny przez dokładne skasowanie ról common/difference w generatorze. Przewaga wielolagowa nad nim nie jest dowodem przewagi nad konkurencyjnymi metodami korzystającymi z tego samego pełnego sygnału.
- Antisymmetry residual po gauge diag(sqrt(-c/b),1) jest algebraicznie0 dla każdego b*c<0. W28 skończonych przypadkach bazowych max1.39e-16. To nie niezależny test mechanizmu.
- derivative_residual_A/B używa przekształconej macierzy na nieprzekształconych xx/yy; ma błąd spójności współrzędnych, lecz nie wchodzi do derivative_pass, więc nie wyjaśnia31/31.
- 'Przedziały pamięci' są zakresem wyników dla progów0.8/1.2 nominalnego cutoff, nie skalibrowanym przedziałem ufności. Prawda operational ma ten sam1% próg SVD. Typowy exact order[8,16,20], operational[8,12,12]. Nie utożsamiać93/93 coverage z odzyskaniem dokładnej minimalnej pamięci.
- Post-audyt domain_cascade używa prawdziwych par/rodzin, a retained_by_memory to running max wcześniejszej poprawności. Rysunek nie jest niezależną walidacją autonomicznego zachowania tożsamości.
- 88.65%/94.32% oszczędności zapytań jest wobec wyczerpującego surveyu216/432, nie mocnego aktywnego baseline. Algorytm zawsze zadaje24 sondy bazowe i ewentualnie4 zaciski; dla w pełni symetrycznego zbioru parowań każdy nierozwiązany port ma identyczną entropię.

## Co zostaje wartościowe

Jawny kontrakt obserwacji/interwencji, rozdzielenie identyfikowalnej struktury publicznej od prywatnej reprezentacji, działające wielolagowe parowanie, odtwarzalne negatywne kontrole i skromna procedura adaptacyjnych zacisków. Rząd Hankela/SVD, rekurencja2×2, basis common/difference i maksymalizacja entropii są znanymi składnikami. Potencjalny wkład jest w ich połączeniu w zadaniu śledzenia hierarchii, o ile przejdzie testy niezmienniczości i porównania na niezależnym generatorze.

## Następny test

Naprawić orientację/gauge z danych lub pracować na niezmienniczych podprzestrzeniach. Zamrożony model przetestować na losowych relabelingach, znakach i skalach kanałów oraz na generatorze przygotowanym niezależnie. Porównać z prostym wielolagowym matchingiem, subspace identification i losowym/najbliższym nierozwiązanym zaciskiem przy tym samym budżecie. Bez tego nie awansować globalnego certyfikatu do głównych perełek naukowej nowości.
