# Plan przejścia v0.25E → v0.25F

v0.25E dała dokładny podział `own + escrow` oraz odwracalny `REOPEN/RESEAL`, ale każde niezerowe złamanie symetrii było ostatecznie rozróżnialne.

v0.25F zachowuje całą warstwę dokładną i nakłada na nią observera o skończonych zasobach. Nowy kernel nie zmienia topologii ani LIFT. Rozstrzyga jedynie, kiedy ukryty moduł może stać się operacyjnie aktywną pamięcią własną.
