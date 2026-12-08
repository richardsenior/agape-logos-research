# Wyniki w skrócie — v0.31B

## Najważniejsze odkrycie

\[
E_+=\xi+\xi',\qquad E_-=\xi-\xi',
\]

\[
\Theta_\xi=\frac{E_-}{E_+},
\qquad
\frac{1-\Theta_\xi}{1+\Theta_\xi}=\frac{\xi'}{\xi}.
\]

Pochodna jest dokładnym kanałem różnicy względem wspólnego łoża \(\xi\). RH jest równoważna pasywności/wewnętrzności tego odbicia.

## Liczby

| test | wynik |
|---|---:|
| pary bliźniacze do \(10^7\) | 58 980 |
| częściowa suma Bruna | 1.7383570439 |
| norma² logarytmicznego stanu bliźniaczego | 1.8053271123 |
| energia pochodnej na \(\sigma=1/2\) | 37.2204712419 |
| błąd tożsamości portu/Cayleya | poniżej \(4\cdot10^{-55}\) |
| naruszenia \(|\Theta_\xi|\le1\) na siatce z \(\operatorname{Im}z>0\) | 0 |
| maks. \(|\Theta|\) w symetrycznym kontrświecie poza osią | 72.31785256 |
| komórki w teście naiwnej pasywności | 5 000 |
| udział naruszeń naiwnego odbicia | 10.8656% |
| maks. naiwne wzmocnienie | 649.1648032 |
| błąd teleskopowania echa międzybramowego | \(3.57\cdot10^{-15}\) |

## Co przechodzi

- łoże Bruna jest śladowe i zwarte;
- pełny logarytmiczny stan bliźniaczy ma skończoną energię na \(1/2\);
- \(\xi\pm\xi'\) tworzą dokładny dwuport;
- znak strumienia jest dokładnie \(4|\xi|^2\Re(\xi'/\xi)\);
- ograniczone wnętrze po sandwiczu Bruna daje operator klasy śladowej.

## Co odpada

- sama zwartość;
- sama symetria względem \(1/2\);
- proste normalizowanie każdego wnętrza do jednej komórki;
- założenie, że Brun automatycznie kontroluje pochodną;
- użycie samej masy wnętrza bez pamięci położenia i fazy.

## Brakujący obiekt

Minimalna pasywna koligacja, której ekranem jest półgęstość Bruna, a funkcją charakterystyczną dokładnie

\[
\Theta_\xi(z)=\frac{\xi-\xi'}{\xi+\xi'}.
\]

Musi być analityczna, kontrakcyjna, wierna i pozbawiona ciemnego sektora.

```text
RH_PROVED = false
```
