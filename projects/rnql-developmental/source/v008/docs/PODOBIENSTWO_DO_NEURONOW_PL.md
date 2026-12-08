# Czy to jest podobne do neuronów?

## Podobieństwo architektoniczne

W obu przypadkach prosty element może uczestniczyć w wielu kontekstach, a nieliniowa kompozycja tworzy cechy, których nie ma żadne wejście osobno.

W modelu relacyjnym:

\[
P_2,P_3\to[P_2,P_3]\to[P_2,[P_2,P_3]].
\]

W układzie neuronalnym podobną rolę mogą pełnić:

- lokalne nieliniowości dendrytyczne;
- mieszana selektywność na kombinacje zmiennych;
- dynamika rekurencyjna przechowująca kontekst w stanie populacji.

## Ważna różnica

Generator RNQL jest dokładną transformacją z jawną odwrotnością, komutacją i certyfikatem. Neuron biologiczny jest układem ciągłym, zaszumionym, plastycznym i zależnym od metabolizmu. Nie ma dowodu, że mózg przypisuje komutatorom liczby pierwsze ani że pojedynczy neuron implementuje tę konkretną algebrę.

Najbliższą analogią nie jest więc:

```text
jeden generator = jeden neuron
```

lecz:

```text
rdzeń relacji             ↔ stabilny motyw odpowiedzi
włókno kontekstów         ↔ mieszana selektywność
komutator                 ↔ nieliniowa cecha kombinacji wejść
imprint / rekurencja      ↔ stan pamięci sieci
```

## Co należałoby testować

Aby analogia stała się hipotezą neurobiologiczną, trzeba zmierzyć, czy:

1. odpowiedź na sekwencję `AB` różni się od `BA` po kontroli bodźców;
2. różnica jest przewidywalna jako stabilny operator kontekstowy;
3. kolejny eksperyment `A` z tym operatorem ujawnia nowy, niezależny wymiar;
4. wynik przenosi się między sesjami i nie wynika tylko z arbitralnego dekodera.

v0.8 nie wykonuje takiego eksperymentu. Dostarcza jedynie ścisły język, w którym można go zaprojektować.
