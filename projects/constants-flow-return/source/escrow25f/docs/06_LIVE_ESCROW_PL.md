# Żywe escrow

`SEAL` wyłącza ukryty moduł z aktywnego predyktora, ale nie zatrzymuje jego ewolucji. Pełna pamięć relacyjna nadal spełnia:

\[
m_{t+1}=T_{full}m_t.
\]

Kontrola negatywna aktualizuje pamięć własną, lecz zamraża współrzędne escrow. Już po kilku pełnych returnach powstaje niezerowy błąd przyszłego readbacku.

Wniosek: escrow jest oszczędne obliczeniowo na porcie aktywnym, ale pozostaje żywym nośnikiem proweniencji i możliwej przyszłości.
