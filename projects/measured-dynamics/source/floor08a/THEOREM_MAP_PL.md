# MRK v0.8A — mapa twierdzeń

| ID | Treść | Zależności | Status |
|---|---|---|---|
| T8.1 | Residual projekcyjny kandydata jest ortogonalny do starego span-u w granicy zerowej regularyzacji | definicja projekcji | dokładne; numerycznie certyfikowane przy ridge |
| T8.2 | Cykliczny lift jest wycentrowany i kowariantny względem przesunięcia ringu | jawna postać `R` | dokładne dla implementacji |
| T8.3 | Oś redundantna nie zwiększa rangi przestrzeni reprezentacji | algebra liniowa | dokładne |
| T8.4 | Każda przyjęta oś ma indywidualny witness konieczności na holdoucie | zamrożony protokół | warunkowe |
| T8.5 | Przewaga nad topology-destroyed control certyfikuje swoistość względem badanego porządku ringu | jawna klasa kontroli | warunkowe, nie dowodzi jedyności topologii |
| T8.6 | Brak narodzin jest wiarygodny tylko przy dodatnich i zerowych kontrolach czułości | metodologia testu | definicyjne |
| T8.7 | Detektor odzyskuje rangę 1 i 2 na zmierzonym nośniku z wstrzykniętą relacją | kontrola obliczeniowa | potwierdzone w v0.8A |
| T8.8 | Detektor nie tworzy piętra w kontroli zerowej | kontrola obliczeniowa | potwierdzone w v0.8A |
| T8.9 | Przy niemal równych wartościach singularnych podprzestrzeń może być stabilna, mimo że baza osi jest niejednoznaczna | geometria podprzestrzeni | dokładne pojęciowo; kontrola PASS |
| T8.10 | W surowych danych Silverbox i Cascaded Tanks istnieje konieczne nowe piętro w tej reprezentacji | test pomiarowy | **niepotwierdzone** |
| T8.11 | Liczba 12 jest fundamentalnym wymiarem badanych urządzeń | brak odpowiedniego dowodu | **niebadane** |
| T8.12 | Cykliczna karta opóźnień jest fizyczną topologią urządzenia | brak identyfikacji fizycznej | **nieuprawnione** |
