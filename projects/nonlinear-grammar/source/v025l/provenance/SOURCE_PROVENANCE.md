# Pochodzenie materiałów

Pakiet v0.25J zachowuje w katalogu `provenance/`:

- dzisiejszą syntezę minimalnego zarodka MRK i konstytucji pamięci `3+1`;
- specyfikację jądra v0.25A;
- dostępne raporty oraz plany przejścia wcześniejszych bramek;
- pełny raport i werdykt v0.25I jako bezpośrednią kotwicę regresyjną.

Nowa warstwa v0.25J nie czyta raportów interpretacyjnych podczas podejmowania decyzji. Uruchamia v0.25I jako odziedziczoną kotwicę, a następnie buduje osobną warstwę negocjacji decoderów z zamrożonego kontraktu `config/frozen_protocol.json`.

Dokładne mapy świata znajdują się wyłącznie w sekcji `decoder_negotiation/audit_only_true_links`. Służą do wygenerowania sparowanych lokalnych returnów i późniejszego audytu zewnętrznego. Funkcje kernela wyznaczające decoder nie przyjmują tych map ani ich współczynników.

Nowe wyniki pochodzą z:

- exact-rational par lokalnych punktów należących do tego samego publicznego zdarzenia;
- endogenicznego wyboru kotwic zwiększających rząd afiniczny;
- niezależnej rekonstrukcji obu kierunków linku;
- dokładnego testu roundtrip i osobnych holdoutów;
- lokalnego składania certyfikowanych linków w atlas;
- testu kowariancji gauge i holonomii cyklu;
- kontroli wspólnej ślepej osi, narzucenia jednostronnego, osobliwości, duplikacji i zmiany wersji relacji.

Interpretacja dotycząca narodzin wspólnego języka jest operacyjną analogią struktury modelu. Nie jest wejściem do kernela ani certyfikowanym twierdzeniem o języku naturalnym, psychologii, świadomości lub fizyce.

## Rozszerzenie v0.25K

Pakiet v0.25K zachowuje v0.25J jako pełną kotwicę regresyjną, lecz nowa warstwa runtime nie otrzymuje już sparowanych identyfikatorów wspólnych returnów.

Dokładna odpowiedniość zdarzeń, bazowa mapa afiniczna oraz dwa współczynniki modyfikatorów znajdują się wyłącznie po stronie generatora `shared_event_sheaf/audit_only_world` i zewnętrznego audytora. Funkcje `enumerate_structural_correspondences`, `learn_local_decoder_sheaf` i `negotiate_correspondence_and_sheaf` nie przyjmują ukrytej mapy ani współczynników.

Nowe wyniki pochodzą z:

- izomorfizmów dwóch lokalnych grafów zdarzeń o rozłącznych identyfikatorach;
- endogenicznego odkrycia trzech maksymalnych lokalnych patchy;
- odrzucenia kandydackich odpowiedniości, które nie rodzą minimalnej lokalnej gramatyki;
- dokładnego wyprowadzenia afinicznego prefiksu i dwóch lokalnych ścinań kwadratowych;
- niezależnego odkrycia kompilatora odwrotnego;
- exact holdout, overlap restriction i eventwise roundtrip;
- zewnętrznej ablac­ji globalnych wielomianów stopnia 1–4;
- kontroli symetrii, brakującego zdarzenia, naruszonej nakładki, naruszonego holdoutu, jednostronności, rechartu i zmiany wersji modyfikatora.

Stwierdzenie o braku globalnego kompilatora jest ograniczone do zamrożonej klasy reprezentacji. Pakiet nie twierdzi, że nie istnieje dowolna globalna funkcja interpolująca skończone dane.
