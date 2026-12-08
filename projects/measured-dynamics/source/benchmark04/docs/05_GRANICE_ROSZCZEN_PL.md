# Granice roszczeń MRK v0.4

## Można twierdzić

1. Zbudowano wykonywalną, skończoną gramatykę aktywnych rozszerzeń modelu.
2. Łańcuchy wybrano bez używania oficjalnego ogona testowego do dopasowania i selekcji.
3. Symulator jest przyczynowy względem dozwolonego interfejsu: pełne `u`, pierwsze 50 próbek `y`.
4. Na Silverbox wybrany gładki model nieliniowy przeniósł się bardzo dobrze na trzy oficjalne przekroje.
5. Na kontrolowanym Bouc–Wenie orientowana pamięć `CYCLE` przeniosła się na niezależne wymuszenie.
6. `BRANCH` nie przeniósł się na Cascaded Tanks, mimo lokalnego sukcesu walidacyjnego.
7. Lokalny aktywny podpis residualu nie jest wystarczającym certyfikatem niezmienniczego mechanizmu.

## Nie można jeszcze twierdzić

1. że typy `PORT/REFINE/EXTEND/BRANCH/CYCLE` są kompletną ontologią residuali;
2. że aktywny recognizer odkrywa dowolne prawa poza skończoną biblioteką;
3. że sukces Silverbox jest nową klasą predyktora — finalny model jest wielomianowym NARX-em;
4. że `CYCLE` został potwierdzony na rzeczywistym układzie histeretycznym — Bouc–Wen jest kontrolą symulowaną;
5. że wynik był niezależnie prerejestrowany lub administrowany; przedtestowy seal obejmował konfigurację, nie pełny kod;
6. że testy dowodzą kwantowej natury relacji, DNA lub świadomości;
7. że typ residualu jest rozpoznawany per próbka;
8. że jedna porażka zbiorników obala samą ideę MRK — obala konkretny certyfikat v0.4.

## Szczególna ostrożność interpretacyjna

### `REFINE`

Może oznaczać, że gładka lokalna baza jest potrzebna. Nie dowodzi, że model odnalazł biologiczny kod DNA. W warstwie formalnej DNA pozostaje adresem przekroju.

### `BRANCH`

Wykrycie progowej cechy nie dowodzi fizycznego przepełnienia, jeśli cecha nie jest stabilna między środowiskami. v0.4 właśnie pokazało taki przypadek.

### `CYCLE`

Przewaga orientowanej pamięci nad symetryczną kontrolą wskazuje potrzebę historii obiegu w danym modelu. Nie dowodzi topologicznej pamięci materii bez dodatkowego fizycznego mapowania.

### „Samorozpoznanie”

Termin jest dozwolony tylko w sensie operacyjnym: model bada własne legalne rozszerzenia i rozpoznaje, która klasa zmniejsza residual. Nie oznacza fenomenalnej świadomości.
