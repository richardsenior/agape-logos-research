# Lokalne i globalne - jak części tworzą wspólną strukturę

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Projekt sprawdza, jak z lokalnych opisów odtworzyć całość i jaką rolę odgrywają relacje między częściami. Posługuje się kontrolowanym przykładem matematycznym: zlicza punkty trzech krzywych eliptycznych w arytmetyce ciał skończonych, a następnie buduje opis ich wspólnego obiektu. Lokalna pamięć przyjmuje postać krótkiej reguły odtwarzającej kolejne zliczenia. Połączenie tych reguł wymaga uwzględnienia składników związanych z pojedynczymi częściami, parami i całą trójką. Dzięki temu można dokładnie prześledzić, skąd bierze się informacja potrzebna na poziomie globalnym.

W osobnym teście parametry wyznaczono wyłącznie z czterech pierwszych zliczeń dla każdej z trzech krzywych. Otrzymany model poprawnie przewidział trzy następne globalne liczności, z błędami równymi zeru. Kontrole zmian współrzędnych sprawdziły, czy wynik zależy od struktury, czy od sposobu jej zapisania. Dodatkowy kontrprzykład pokazał, że symetria wzajemności sama nie gwarantuje dodatniości formy matematycznej używanej w opisie.

Badanie stanowi wykonywalny przykład znanych konstrukcji algebraicznych. Reguła globalnego iloczynu jest zadana w generatorze, dlatego wynik dotyczy konkretnej rodziny obiektów. Jego znaczenie polega na precyzyjnym rozwinięciu intuicji, że lokalna perspektywa może ujawniać część większej struktury. Odtworzenie całości wymaga odpowiednich danych, zgodności oraz właściwej reguły składania. Dalsze eksperymenty mają rozróżniać sumę, iloczyn i bardziej złożone zależności, a także wskazywać sytuacje, w których dostępna informacja nie pozwala jednoznacznie wyznaczyć całości.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Uruchomienie

W katalogu projektu:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Polecenie odpowiada obu pozycjom `smoke` i `reproduce` w [PROJECT.json](PROJECT.json). Weryfikacja z 16.11.2026 trwała około 31 sekund. Odtworzono 21/21 oryginalnych kryteriów; dodatkowa prognoza trzech dalszych stopni z parametrów uczonych wyłącznie na czterech pierwszych obserwacjach dała błędy `[0, 0, 0]`.

## Wyniki i pochodzenie

- [Świeża weryfikacja i oddzielna prognoza](results/verification.json).
- [Świeży wynik oryginalnej bramki](results/original_gate.json).
- [Źródła i hashe](PROVENANCE.json).
- [Oryginalna licencja MIT](LICENSE_CODE_MIT.txt).

Generator definiuje globalne liczności jako iloczyn lokalnych liczności. Projekt jest benchmarkiem znanych struktur algebraicznych; nie dostarcza dowodu klasycznej hipotezy Riemanna. Pełny opis wyraźnie rozróżnia oryginalną rekonstrukcję warunkową od dodanej prognozy bez dostępu do danych testowych.
