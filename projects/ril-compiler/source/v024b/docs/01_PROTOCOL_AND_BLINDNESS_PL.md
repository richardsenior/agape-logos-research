# Protokół i zaślepienie

Protocol seal: `4fdf9617c6c4fdf8053abbcb461c8cecf1ff93e908b049d6fceb9a6605fc381c`.

Formalna część jest obliczeniowo ślepa na ukrytą mapę. Klucz znajduje się w `unblind/` i nie jest objęty wejściem ewaluatora ani sealem protokołu.

Część empiryczna ma status `POST_EXPLORATORY_PROTOCOL_SEALED_REPLAY_NOT_INVESTIGATOR_BLIND`. Dane i część eksploracyjnych statystyk były znane, dlatego nie ma roszczenia do niezależnego blindu.

W `docs/archived_protocol_attempt/` zachowano niewykonaną wcześniejszą wersję protokołu zewnętrznego holdoutu. Nie uczestniczy ona w wynikach.
