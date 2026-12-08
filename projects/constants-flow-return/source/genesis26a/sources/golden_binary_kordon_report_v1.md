# Złota binarna jako kordon — raport v1

## Pytanie
Czy literalne rozwinięcie dwójkowe złotej liczby może działać jak "kordon" poprawiający ruch
po dyskretnym grafie 12+1?

Porównałem dwie rzeczy:
1. **bity frakcyjnej części złotej liczby** `phi-1`,
2. **Fibonacci word / Sturmian word** o nachyleniu `1/phi^2`, czyli złoty kordon substytucyjny.

## Wynik główny
- **Literalne bity phi** nie wyglądają jak mocno samopodobny fraktal w sensie dyadycznym.
  W prefiksie 8192 bitów mają złożoność blokową praktycznie maksymalną:
  dla długości `k=1..10` liczba różnych bloków wynosi odpowiednio `2,4,8,...,1024`.
- **Fibonacci word** ma dokładnie minimalną złożoność Sturmian:
  dla długości `k=1..10` liczba różnych bloków wynosi `k+1`.
- W grafie 12+1 **oba** sygnały poprawiają stan lokalny względem prostego BBP-only,
  ale **Fibonacci word** działa trochę lepiej i stabilniej niż literalne bity phi.

## Test grafowy (`N=50000`)
Warianty używają 2- lub 4-bitowego mikrobloku jako lokalnej fazy kordonu,
plus fazy HP z `event_q(n)`.

| variant   |   prime_mean_dist |   comp_mean_dist |   ratio |      mcc |   precision |   recall |
|:----------|------------------:|-----------------:|--------:|---------:|------------:|---------:|
| phi4      |          0.627046 |          1.52542 | 2.43271 | 0.280246 |    0.186628 | 0.874736 |
| fib4      |          0.477981 |          1.53584 | 3.21318 | 0.290004 |    0.213003 | 0.7655   |
| phi2      |          0.463367 |          1.52502 | 3.29117 | 0.273973 |    0.212787 | 0.710249 |
| fib2      |          0.477981 |          1.51737 | 3.17453 | 0.294335 |    0.216071 | 0.7655   |

## Interpretacja
- `phi2` i `phi4` dają wyraźny sygnał prime-like, więc literalne bity phi nie są bezużyteczne.
- Ale **`fib2` jest najlepszy** według MCC.
- To sugeruje, że **samopodobność potrzebna do sterowania ruchem siedzi bardziej w mechanice
  Sturmian/Fibonacci niż w samych bitach rozwinięcia dwójkowego phi**.

## Dyadyczna samopodobność
### Bity phi
|    L |      sim |   ones_a |   ones_b |
|-----:|---------:|---------:|---------:|
|   16 | 0.375    | 0.625    | 0.625    |
|   32 | 0.5      | 0.625    | 0.5625   |
|   64 | 0.46875  | 0.59375  | 0.46875  |
|  128 | 0.554688 | 0.53125  | 0.445312 |
|  256 | 0.550781 | 0.488281 | 0.460938 |
|  512 | 0.498047 | 0.474609 | 0.554688 |
| 1024 | 0.524414 | 0.514648 | 0.482422 |
| 2048 | 0.510742 | 0.498535 | 0.491699 |
| 4096 | 0.500488 | 0.495117 | 0.490723 |

### Fibonacci word
|    L |      sim |   ones_a |   ones_b |
|-----:|---------:|---------:|---------:|
|   16 | 0.75     | 0.375    | 0.375    |
|   32 | 0.5625   | 0.375    | 0.375    |
|   64 | 0.25     | 0.375    | 0.375    |
|  128 | 0.789062 | 0.375    | 0.382812 |
|  256 | 0.566406 | 0.378906 | 0.382812 |
|  512 | 0.236328 | 0.380859 | 0.382812 |
| 1024 | 0.734375 | 0.381836 | 0.381836 |
| 2048 | 0.466797 | 0.381836 | 0.381836 |
| 4096 | 0.236084 | 0.381836 | 0.38208  |

W bitach phi podobieństwo sąsiednich bloków szybko stabilizuje się około `0.5`,
czyli jak dla sekwencji quasi-losowej.
W Fibonacci word widać nieregularną, ale wyraźnie nielosową strukturę między blokami.

## Złożoność blokowa
### Bity phi
|   k |   distinct |   max_possible |
|----:|-----------:|---------------:|
|   1 |          2 |              2 |
|   2 |          4 |              4 |
|   3 |          8 |              8 |
|   4 |         16 |             16 |
|   5 |         32 |             32 |
|   6 |         64 |             64 |
|   7 |        128 |            128 |
|   8 |        256 |            256 |
|   9 |        512 |            512 |
|  10 |       1024 |           1024 |

### Fibonacci word
|   k |   distinct |   max_possible |
|----:|-----------:|---------------:|
|   1 |          2 |              2 |
|   2 |          3 |              4 |
|   3 |          4 |              8 |
|   4 |          5 |             16 |
|   5 |          6 |             32 |
|   6 |          7 |             64 |
|   7 |          8 |            128 |
|   8 |          9 |            256 |
|   9 |         10 |            512 |
|  10 |         11 |           1024 |

To jest najmocniejszy argument:
- **bity phi**: prawie maksymalna złożoność,
- **Fibonacci word**: minimalna złożoność `n+1`.

## Wniosek roboczy
Jeśli chcesz dodać "złoty kordon" do grafu, to najlepsza wersja brzmi:

> **nie używać gołych bitów phi jako głównej geometrii przejść,**
> tylko użyć **Sturmian/Fibonacci word** jako kordonu ruchu,
> a bity phi co najwyżej jako drobną mikroperturbację fazy.

To dobrze pasuje do Twojego obrazu:
- `BBP/pi` = lokalna mikro-faza,
- `Fibonacci` = kordon transportowy / nachylenie,
- `MRK` = dynamika i późniejsze spłaszczenie.
