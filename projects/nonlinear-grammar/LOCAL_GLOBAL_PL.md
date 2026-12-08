# Lokalny dekoder i globalne sklejenie: ocena v0.25K

Najbardziej konkretnym wykonaniem intuicji „lokalny przekrój / globalna całość” w tej rodzinie jest **skończone pokrycie zgodnymi lokalnymi dekoderami**. Kod v0.25K znajduje się już w v0.25L: podczas audytu porównano wszystkie 26 plików `mrk_core` i stwierdzono identyczność bajtową. Nie dołączamy drugiej kopii tego samego rdzenia.

## Jak działa przykład

Dwa centra mają własne identyfikatory 20 zdarzeń, racjonalne współrzędne dwuwymiarowe i graf lokalności. Program szuka korespondencji grafów, a następnie dopasowuje dekodery trzech lokalnych płatów. Każdy płat zawiera osiem zdarzeń; sąsiednie płaty mają po dwa zdarzenia wspólne. Pokrycie obejmuje więc 8 + 8 + 8 − 2 − 2 = 20 zdarzeń.

Pierwszy dekoder jest afiniczny. Kolejne powstają przez dodanie uporządkowanych kwadratowych ścinań. W przykładzie odzyskiwane są współczynniki 1/2 i −1/3. Dekoder przeciwny jest uczony oddzielnie i odzyskuje odwrotną kolejność operacji. Sprawdzane są dokładność lokalna, zgodność na wspólnych zdarzeniach, pełność pokrycia oraz powrót do punktu początkowego po przejściu w obie strony.

**To wykonany algorytm na konkretnych danych**, a nie wyłącznie metafora. Jego ciekawym elementem jest odmowa certyfikacji, gdy korespondencja jest niejednoznaczna, pokrycie ma lukę lub lokalne reguły kłócą się na nakładaniu.

## Świeża kontrola 16.11.2026

Uruchomienie z katalogu projektu:

```bash
python -m pip install -r requirements.txt
python independent_local_global.py
```

Wynik: **13/13 kontroli protokołu lokalnego sklejenia oraz 4/4 algebraicznych ilustracji granic tezy**. Zapis kontroli wydania: `results/audit_local_global.json`. Kolejne uruchomienia zapisują wyniki w `runs/audit_local_global.json`, pozostawiając zapis wydania bez zmian. Nie jest to ponowienie wszystkich historycznych kampanii poprzedników.

| Sprawdzona własność | Wynik |
|---|---|
| Pokrycie wszystkich zdarzeń i trzy sekcje w obie strony | 20 zdarzeń, 3 sekcje |
| Nakładania sąsiednich sekcji | 2 + 2 zdarzenia, zgodność dokładna |
| Punkty kalibracyjne i walidacyjne | dokładna zgodność |
| Korespondencja odwrotna i powrót | dokładne |
| Niejednoznaczna korespondencja | odrzucona |
| Brak zdarzenia, luka pokrycia | odrzucone |
| Zaburzenie nakładania lub punktu walidacyjnego | odrzucone |
| Zmiana ostatniego modyfikatora | wcześniejsze prefiksy zachowane |

## Co tutaj znaczy „globalny”

Globalnym wynikiem jest rodzina lokalnych reguł, która przypisuje zgodną odpowiedź każdemu zdarzeniu objętemu pokryciem. Nie trzeba wybierać jednej formuły wielomianowej dla całej dziedziny. Zgodność na nakładaniach zapobiega dwóm sprzecznym odpowiedziom dla tego samego zdarzenia.

To precyzyjniejsza wersja intuicji „całość składa się z lokalnych przekrojów”. Słowo **suma** trzeba zastąpić określoną operacją sklejenia. Wspólne fragmenty nie mogą być liczone wielokrotnie, a brakujących fragmentów nie wolno uznać za poznane.

Dodana kontrola obrazuje to na wektorze W = (2,3,5). Dwa przekroje to (2,3) i (3,5). Ich zwykła suma po włożeniu do wspólnej przestrzeni daje (2,6,5); dopiero uwzględnienie krotności pokrycia odzyskuje W. Sam pierwszy przekrój pasuje równie dobrze do (2,3,5) i (2,3,17), więc nie identyfikuje całego stanu.

## Granice dowodu i nowości

1. **Skończony przykład.** Pokrycie obejmuje 20 dyskretnych punktów. Zgodność na tych punktach nie jest dowodem zgodności na całym ciągłym obszarze.
2. **Celowo przygotowane nakładania.** Generator wybiera wspólne zdarzenia tak, aby dodawany modyfikator działał na nich jak identyczność. Nie wykazano wyniku dla dowolnej geometrii nakładań ani dla dowolnego szumu.
3. **Ograniczona gramatyka.** v0.25K szuka w zadanej rodzinie map afinicznych i czterech typów kwadratowych ścinań PRE/POST × X/Y. Udane odzyskanie nie dowodzi kompletności dla ogólnych map nieliniowych.
4. **Walidacja uczestniczy w wyborze.** Punkty nazwane w oryginale `holdout` pomagają certyfikować korespondencję i kompilator. Są wejściem walidacyjnym, nie osobnym nietkniętym końcowym zbiorem testowym.
5. **Brak jednej formuły ma ograniczony sens.** W tym przykładzie nie znaleziono pojedynczej mapy wielomianowej stopnia całkowitego 1–4 pasującej do wszystkich par. Nie jest to dowód nieistnienia dowolnej globalnej funkcji ani interpolantu wyższego stopnia.
6. **Powrót nie dowodzi prawdziwości zewnętrznej.** Dokładna odwracalność jest certyfikatem wewnętrznej zgodności. Nie dowodzi poprawności interpretacji fizycznej lub semantycznej.

Wartość naukowa leży w jawnej procedurze negocjowania pokrycia i wykrywaniu przeszkód sklejenia. Matematyczne idee atlasu, ograniczeń i sklejenia są znane; nowość całego algorytmu wymaga porównania z istniejącymi metodami dopasowania atlasów i synchronizacji map. Wyników nowszej gramatyki v0.25L nie wolno automatycznie przypisywać temu starszemu, węższemu testowi.

## Pochodzenie

Pierwotny snapshot: [MRK v0.25K](https://drive.google.com/file/d/16o4kvxIA4X8zGgAM8K0UGIOM6hJLeT_5/view). W tej paczce używany jest niezmieniony `source/v025l/mrk_core/sheaf_experiment.py` oraz `layered_sheaf.py`. Raport historyczny v0.25K jest zachowany w `source/v025l/provenance/REPORT_v0_25K_PL.md`. Nowy skrypt audytu zapisuje hashe wykorzystywanego rdzenia. Wzory z wektorem i dwiema funkcjami są dodatkowymi ilustracjami audytu, nie wynikami oryginalnej kampanii.
