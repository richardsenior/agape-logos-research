# 7. Decyzja architektoniczna po MRK v0.8A

## 7.1. Jądro

Nie zmieniać:

- niezmienników wspólności i różnicy;
- pamięci cyklu;
- proper residualu;
- rozdzielenia pamięć–wyobraźnia;
- osiowej konieczności wymiaru;
- rozróżnienia globalne–kontekstowe–nieznane.

Hash `mrk_core.py` pozostaje zgodny z v0.7B.

## 7.2. Co v0.8A ujawniło jako brakujący składnik

v0.7B zakładało zamrożony operator relacyjny `R`. Na generatorze syntetycznym operator był zgodny z mechanizmem tworzącym dane. Na danych pomiarowych ta zgodność nie jest dana.

Dlatego następną niewiadomą nie jest już tylko:

\[
\text{ile osi ma nowe piętro?}
\]

lecz wcześniej:

\[
\boxed{
\text{jaka relacja pomiędzy modami jest właściwym liftem?}
}
\]

## 7.3. Nie obniżać progów

Kandydat Tanks nie przegrał wyłącznie przez MDL. Przegrał matched-random, topology specificity i free-run. Strojenie progów do jego przyjęcia byłoby błędem post-selection.

## 7.4. Zachować dark-depth scan

W przyszłej architekturze głębokość bez emitowanej osi może pozostać legalnym operatorem transportowym, jeżeli późniejsza oś:

- jest swoista dla całej kompozycji;
- transferuje się między środowiskami;
- przechodzi ciągły readback;
- przewyższa operator o podobnej złożoności bez ciemnego etapu.

## 7.5. Rozdzielić trzy decyzje

Po v0.8A architektura powinna jawnie rozdzielać:

```text
LIFT_DISCOVERY   — jaka relacja tworzy następny przekrój?
FLOOR_BIRTH      — czy residual wymaga nowej przestrzeni?
AXIS_COUNT       — ile osi tej przestrzeni jest koniecznych?
```

v0.7B rozwiązuje trzecią decyzję warunkowo. v0.8A pokazuje, że pierwsza nie może pozostać ukrytym założeniem.

## 7.6. DNA

Interpretacja pozostaje niezmieniona: DNA wybiera przekrój w istniejącym atlasie. Odkrywanie nowego liftu nie jest kolejną cyfrą DNA; jest rozszerzeniem samego atlasu relacji.
