# Audyt źródła i ślepoty v0.26D

## Źródło

Bramka dziedziczy bez zmian plik `pubchem_periodic_table.csv` z pakietu v0.25N.

SHA-256 źródła:

```text
efcadb3dd180bd06fc0fa069a81082e86553ba2b8b5d679b7827bb8c03afd3ce
```

Do badania weszły 93 rekordy posiadające zmierzone: promień atomowy, pierwszą energię jonizacji, temperatury topnienia i wrzenia oraz gęstość. Brakujące elektroujemności i powinowactwa elektronowe były imputowane medianą zbioru uczącego wraz z osobnym kanałem brakującej wartości.

## Firewall etykiet

Runtime używa wyłącznie:

- konfiguracji elektronowej bez rozwijania rdzenia gazu szlachetnego;
- elektroujemności, energii jonizacji i powinowactwa;
- promienia, gęstości i stanu skupienia;
- temperatur topnienia i wrzenia;
- listy stanów utlenienia.

Runtime nie otrzymuje:

- `AtomicNumber`;
- `Symbol`;
- `Name`;
- `GroupBlock`;
- `YearDiscovered`;
- `AtomicMass`;
- koloru CPK.

## Podział

Anonimowy podział został zamrożony przed uruchomieniem holdoutu:

- development: 55;
- validation: 18;
- final holdout: 20.

Hiperparametry zostały wybrane wyłącznie z development/validation. Dopiero po zapisaniu `model_freeze.json` i jego skrótu model został ponownie dopasowany na 73 anchorach i uruchomiony na finalnym holdoucie. Każda z czterech perspektyw holdoutu miała niezależnie przemieszany porządek rekordów.

## Co było znane podczas uczenia

Dla anchorów znano jedynie fakt, które lokalne pomiary są tym samym zdarzeniem kalibracyjnym. To odpowiada wspólnym returnom potrzebnym do narodzin decodera w v0.25J. Nie używano nazwy ani liczby atomowej.

## Co otwarto po zamrożeniu

Po zapisaniu wszystkich anonimowych wyników audytor otworzył:

- liczbę atomową;
- symbol i nazwę;
- masę atomową;
- kategorię `GroupBlock`.

Etykiety służą jedynie do oceny korespondencji i audytu domknięć powłok.
