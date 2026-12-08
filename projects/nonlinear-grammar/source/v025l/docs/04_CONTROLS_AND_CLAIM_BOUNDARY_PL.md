# Kontrole i granica twierdzeń v0.25I

## Kontrole zaliczone

- dokładne składanie stripów przez dwa lokalne decodery;
- duplikat rootu;
- sfałszowany digest;
- zmiana przedziału bez aktualizacji proweniencji;
- replay z inną epoką docelową;
- nieznany link decoder;
- pętla relay;
- nieznany decoder;
- wspólna ślepota dwóch często zgodnych źródeł;
- dokładny `REOPEN` błędnego soft seal;
- rozróżnienie błędu źródła i dryfu relacji;
- odmowa niepełnego certyfikatu dryfu;
- niezerowa holonomia atlasu;
- brak kopiowania pamięci prywatnej;
- brak dziedziczenia zaufania przez relay.

## Granica wyniku

Model jest syntetyczny i dokładny. Zakłada:

- dwa wymiary lokalnego chartu;
- afiniczne, odwracalne decodery;
- wymierną arytmetykę;
- ograniczone przedziały błędu;
- synchroniczne epoki;
- lokalne liniowe prędkości;
- znany atlas sąsiedztwa;
- zamrożoną gramatykę zaufania.

Digest zapewnia integralność plików eksperymentu, nie bezpieczeństwo kryptograficzne. Nie ma modelu aktywnego przeciwnika, kluczy, podpisów ani odporności na collusion.

Wyniku nie należy przedstawiać jako twierdzenia o psychologii, społeczeństwie, ekonomii, świadomości ani fizyce.
