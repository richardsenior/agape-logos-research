# Nieliniowy rząd lokalny

Sonda nieliniowa zastępuje liniowy impuls składnikiem sześciennym i propaguje styczną metodą forward-mode.

W punkcie dokładnie symetrycznym jedna skalarna pochodna pozostaje widoczna, lecz jej przestrzeń nie jest domknięta przez `J`. Po odsunięciu od centrum dwa kierunki stają się niezależne i tworzą jeden pełny zorientowany carry.

Wniosek roboczy:

\[
\kappa_J=\kappa_J(x,\mathsf P,H,n).
\]

Sonda korzysta z `float64`; rząd sprawdzono przy trzech mnożnikach tolerancji. Jest kontrolą diagnostyczną, nie częścią dokładnego twierdzenia wymiernego.
