# Raport techniczny v0.6

## 1. Pytanie badawcze

Moduł bada dwa niezależne pytania.

1. Czy jawny loop integral, używający tych samych regulowanych modów w samoenergii i vertexie, odzyskuje pełny podział Ward–Ball–Chiu + osiem tensorów poprzecznych?
2. Czy kolejne, zewnętrzne bloki zer ζ pełnią uprzywilejowaną rolę interpreterów niewidzianego przepływu napięcia 12D pomiędzy skalami QED?

Rozdzielenie jest obowiązkowe. Pozytywny wynik QED nie może automatycznie potwierdzać hipotezy ζ.

## 2. Wykonany model QED

Stosujemy euklidesowy propagator fermionowy `S(p)=(-i gamma·p+m)/(p²+m²)` oraz kowariantny kernel fotonowy z masą IR i odejmowaniem Pauli–Villarsa. Samoenergia i vertex korzystają z identycznej kwadratury 4D i identycznego kernela. Dzięki temu korekcyjna tożsamość Warda jest kontrolą przyczynową wspólnych modów, a nie osobnym wzorem dopisanym po obliczeniu.

Główna kwadratura użyła `38016` punktów.

## 3. Wynik vertexu

| tensor | Re τ | Im τ | |τ| |
|---|---:|---:|---:|
| τ1 | `-4.498077384787e-05` | `4.541621385768e-20` | `4.498077384787e-05` |
| τ2 | `-2.192915152037e-19` | `8.310007592976e-06` | `8.310007592976e-06` |
| τ3 | `9.732898518399e-20` | `2.486789225023e-04` | `2.486789225023e-04` |
| τ4 | `5.897460005840e-06` | `-3.005014818178e-19` | `5.897460005840e-06` |
| τ5 | `-1.752824401049e-05` | `5.070603030518e-21` | `1.752824401049e-05` |
| τ6 | `1.075558035819e-19` | `4.079743014936e-06` | `4.079743014936e-06` |
| τ7 | `2.656889656800e-05` | `1.687827709144e-19` | `2.656889656800e-05` |
| τ8 | `-2.271315261425e-20` | `-3.246179124624e-04` | `3.246179124624e-04` |

Residuale:

```text
correction Ward:         1.834194225699e-16
full Ward:               2.862091073607e-16
transverse:              3.931571859899e-11
reconstruction relative: 2.065177292507e-07
```

W cechowaniu Feynmanowskim otrzymano:

```text
max |τ4,τ5,τ7| = 2.940048481867e-19
min |pozostałe| = 1.479390809413e-06
```

Nie jest to odczyt tabeli analitycznej. Wartości pochodzą z bezpośredniej kwadratury loop integral.

## 4. Renormalizacja MOM i readback Warda

Stały kontrterm falowy spełnia `delta Z1 = delta Z2`. Po jego wprowadzeniu residual renormalizowanej tożsamości Warda wynosi:

```text
3.253447426293e-16
```

Kontrterm masowy znika w różnicy odwrotnych propagatorów i nie jest dodawany do vertexu. To pokazuje księgowo, dlaczego readback propagator–vertex wymaga tej samej korekty falowej po obu stronach.

## 5. Osiem tensorów wobec Hodge 3+1+8

Pełna przestrzeń Lorentza i spinora ma rangę `8`. Jednak po rzutowaniu na skierowane bloki pomiędzy czterema rank-one kotwicami Diraca ranga spada do `7`.

```text
full rank:              8
directed transfer rank: 7
Hodge residual rank:    7
combined diag+transfer: 8
null alignment with T1: 1.000000000000
```

Pierwszy tensor jest proporcjonalny do macierzy jednostkowej w przestrzeni spinora. Nie przenosi amplitudy pomiędzy ortogonalnymi kotwicami, lecz zmienia ich odpowiedź diagonalną. Stąd wynik:

```text
8 transverse = 1 bed/diagonal + 7 directed transfer
```

Nie należy utożsamiać go bezpośrednio z `8 Hodge residual`.

To jest falsyfikacja zbyt prostego mostu `8=8`, a jednocześnie wskazanie nowego miejsca dla „łoża”: jeden poprzeczny stopień swobody działa wewnątrz kotwic, nie pomiędzy nimi.

## 6. Zewnętrzny holdout ζ

Użyto zer 37–84 z niezależnej tablicy Odlyzki. Osiem bloków po sześć zer tworzy osiem macierzy `12×12` poprzez prime rotor. Przed wygenerowaniem targetów zamrożono wartości zer, przypisanie bloków, wszystkie kontrole, model predykcyjny i kod providera QED.

Targety tworzą 64 bezpośrednie obliczenia jednopętlowe: osiem torów kinematycznych razy osiem skal. Predyktor widzi pierwszych pięć warstw, a trzy ostatnie pozostają w `evaluation/targets`.

## 7. Wyniki rodzin współrzędnych

| rodzina | mediana błędu śladu | błąd publiczny 4D | błąd pamięci 8D |
|---|---:|---:|---:|
| `EQUAL_SPACED_MATCHED_RANGE` | `1.953687` | `4.158906` | `5.429757` |
| `GRAM_POINTS` | `2.180387` | `3.685517` | `5.036456` |
| `ORTHOGONAL_FRAME` | `0.829419` | `1.053762` | `2.451689` |
| `RANDOM_MATCHED_RANGE` | `3.074259` | `4.898980` | `7.572437` |
| `ZETA_EXTERNAL_BLOCK_PERMUTED` | `2.175002` | `4.271635` | `4.757752` |
| `ZETA_EXTERNAL_CANONICAL` | `2.221753` | `3.184377` | `5.361722` |
| `NATIVE_AFFINE` | `0.046554` | `0.000001` | `0.149480` |

Kanoniczne bloki ζ nie uzyskały przewagi. Ich percentyl wobec 512 zamrożonych permutacji bloków wyniósł `0.875244`.

## 8. Pozytywny wynik ζ

Każda rama ζ była pełnego rzędu i kodowała dowolny ślad 12D bezstratnie przy braku szumu. Skumulowanie ośmiu bloków zmniejszyło błąd rekonstrukcji przy wspólnym szumie o czynnik `8.750639×`.

Słabsza hipoteza pozostaje żywa: kolejne bloki zer mogą być dodatkowymi soczewkami i kontrolami redundancji tego samego napięcia.

Nie przeszła mocniejsza hipoteza: konkretny kolejny blok zer sam wskazuje regułę konkretnej kolejnej warstwy.

## 9. Granica wyniku

Moduł nie wykonuje dimensional regularization, analitycznego limitu regulatorów, dwóch pętli ani pełnej renormalizacji on-shell. Holdout ζ jest ślepy w kolejności wykonania, ale nie jest historycznie podwójnie ślepy. Jego targety są syntetycznymi, choć niezależnie obliczonymi obserwablami modelu jednopętlowego.
