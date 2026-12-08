# MRK: odpowiedź przez wspólny rejestr 2–3

Najpierw przeczytaj `RAPORT_PL.md`, zwłaszcza rozgraniczenie nowego połączenia portów od natywnego generatora.

Uruchom:

```bash
python -m pip install -r requirements.txt
python run_shared_response.py
python validate_exact.py
```

Wymagany Python 3.10 lub nowszy. Wyniki zapisują się w `results/` i nadpisują poprzednią kampanię. Nie ma sieci, uczenia wag ani ukrytego filtra znaku wymiany.

`run.log` pochodzi z pierwszego uruchomienia, `reproduction.log` z ponownego uruchomienia kompletnego pakietu. Metadane czasu i ścieżki mogą się różnić; ziarno oraz kluczowe wyniki algebraiczne i numeryczne są stałe.

Źródłowe `mrk_v026a_original.py` oraz natywne testy zachowano bez zmian. `run_shared_response.py` i `validate_exact.py` są nowymi narzędziami tego eksperymentu.
