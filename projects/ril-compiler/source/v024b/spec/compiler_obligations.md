# Obowiązki kompilatora adapterów

1. Ścisła walidacja schematu i brak niejawnych pól.
2. Dokładnie `ROUTE`, `WRITE`, `RECHART`; `EXTEND` zamknięte.
3. Źródła danych nie mogą wyjść poza katalog pakietu.
4. Program współrzędnych korzysta wyłącznie z białej listy AST.
5. Zakazane kolumny celu są twardym błędem.
6. Splity muszą być rozłączne.
7. Kalibracja odczytuje tylko segment kalibracyjny.
8. Adapter ma jawny poziom dowodu i granicę roszczeń.
9. Każdy build ma deterministyczny receipt SHA‑256.
10. Identyczność szkieletu wygenerowanego przez kompilator nie jest liczona jako dowód mechanizmu.
