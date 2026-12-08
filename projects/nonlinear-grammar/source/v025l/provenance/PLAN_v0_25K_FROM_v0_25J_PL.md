# Plan v0.25K z v0.25J

v0.25J wyprowadziła wzajemne dekodery, ale nadal otrzymywała dopasowane tożsamości wspólnych returnów oraz jedną globalną klasę afiniczną na każdy link.

v0.25K usuwa oba założenia w nowej warstwie runtime:

1. centra posiadają wyłącznie lokalne identyfikatory zdarzeń i lokalne grafy sąsiedztwa;
2. kandydackie odpowiedniości powstają jako izomorfizmy grafów relacyjnych;
3. kandydat przeżywa dopiero, gdy rodzi minimalny lokalny stos dekodera, przechodzi holdout i klei się na nakładkach;
4. decoder nie jest jednym globalnym kompilatorem — jest uporządkowanym prefiksem oraz lokalnymi modyfikatorami `PRE/POST` obowiązującymi na kolejnych warstwach pokrycia;
5. każda nowa warstwa zachowuje digest poprzedniego prefiksu, a zmiana relacji otwiera tylko warstwę, która zawiodła;
6. wspólny obiekt jest skończoną sheaf/presheaf sekcji lokalnych, nie kopią jednego absolutnego języka.

Granica twierdzenia: dokładny skończony graf zdarzeń, wymierna arytmetyka, afiniczna baza i kwadratowe ścinania na łańcuchu trzech lokalnych nakładek.
