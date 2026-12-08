# MRK v0.8A — measured autonomous floor crystallization

Moduł przenosi konstruktor narodzin piętra z MRK v0.7B z generatora syntetycznego na publiczne sygnały pomiarowe Silverbox i Cascaded Tanks.

## Werdykt

```text
PASS_CONSERVATIVE_NO_BIRTH
32 / 32 wymaganych bramek PASS
32 / 33 wszystkich bramek PASS
9 / 9 testów jednostkowych PASS
```

Jedyna niespełniona, niewymagana bramka badawcza brzmi: „co najmniej jedno autonomiczne piętro krystalizuje się w niezmodyfikowanych danych pomiarowych”. W audytowanej reprezentacji nie skrystalizowano żadnej osi.

## Najważniejsza interpretacja

Detektor nie był głuchy:

- odzyskał dokładnie rangę 1 na zmierzonym nośniku z wstrzykniętą osią relacyjną;
- odzyskał dokładnie rangę 2 i osobny witness dla obu osi;
- nie utworzył piętra w kontroli zerowej;
- rozpoznał konieczną podprzestrzeń rangi 2 przy niejednoznacznej bazie osi.

Negatywny wynik na surowych danych oznacza zatem: **zamrożony lift i zamrożone kryteria v0.8A nie znalazły dostatecznie swoistej, niezmienniczej i koniecznej nowej osi**. Nie oznacza, że w rzeczywistych układach nie istnieją wyższe piętra relacyjne.

## Odtworzenie

```bash
python PREPARE_DATA.py
python RUN_FORMAL_CERTIFICATES.py
python RUN_MEASURED_AUDIT.py
python RUN_CONTROLS.py
python CHECK_DETERMINISM.py
python RUN_GATE.py
python -m pytest -q
python CREATE_REPORT_ASSETS.py
python BUILD_MANIFEST.py
```

`RUN_MEASURED_AUDIT.py` wykorzystuje zapisany pełny wynik kosztownej fazy discovery, gdy `results/raw_discovery.json` istnieje. Aby wymusić pełne discovery od początku, należy usunąć ten plik przed uruchomieniem. Zakres końcowego certyfikatu deterministycznego opisano jawnie w `results/determinism_certificate.json`.

## Granica

Jest to retrospektywny audyt publicznych danych, nie niezależnie administrowany blind test. Dwunastoelementowy ring jest cykliczną kartą opóźnieniową modelu, a nie dowiedzioną fizyczną topologią urządzenia.
