# Nieredukowalny carry jako rząd przyszłości

## Surowy kanał nie jest jeszcze carry

Dwa rejestry residualu mogą zawierać tę samą informację o przyszłości. Wtedy surowy wymiar wynosi `2`, ale minimalny rząd wynosi `1`.

## Świadek niezależności

Kierunek residualu jest nieredukowalny, jeżeli istnieje para historii identycznych względem pozostałej pamięci, lecz prowadzących do różnych przyszłych odczytów.

W modelu liniowym wszystkie takie świadki składają się w macierz obserwowalności:

\[
\mathcal O_H=
\begin{pmatrix}
B\\
BA\\
BA^2\\
\vdots\\
BA^{H-1}
\end{pmatrix}.
\]

Jej rząd jest minimalną liczbą współrzędnych pamięci potrzebnych do przewidzenia całego horyzontu.

## Zależność od observera

\[
k=k(\mathsf P,H,n).
\]

- odwracalna zmiana chartu nie zmienia `k`;
- wydłużenie horyzontu może ujawnić nowy kierunek;
- bogatsza perspektywa może zwiększyć `k`;
- projekcja uboższa może skompresować kilka kierunków do jednego.

## Wniosek dla 3+1

`OWN`, `REL`, `SHARED` pozostają trzema miejscami pamięci. Zmienny jest nie typ pamięci, lecz rząd włókna wewnątrz `M^rel`.
