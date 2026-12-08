# Wersje dekodera, escrow i REOPEN

Certyfikowany decoder nie jest wieczny. Gdy nowe dwustronne holdouty przestają pasować do starej mapy, ale niezależne rekonstrukcje obu kierunków tworzą nową wzajemną parę, relacja wykonuje:

```text
REOPEN_DECODER_VERSION
```

Stary decoder trafia do pamięci relacyjnej escrow. Nie zostaje usunięty, ponieważ może być potrzebny do odtworzenia wcześniejszej historii relacji. Jednostronna zmiana nie wystarcza do przepisania wspólnego atlasu.
