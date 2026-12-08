# Proces odwrotny do dekompresji

## Dlaczego nie istnieje zwykła odwrotność

Jeżeli wiele zdań ma ten sam sens operacyjny:

\[
s_1,s_2,s_3\mapsto R,
\]

to z samego \(R\) nie da się odzyskać, które zdanie zostało wypowiedziane.

Podobnie jedna rama może mieć wiele realizacji:

\[
R\rightsquigarrow\{w_1,w_2,\ldots\}.
\]

Odwrotność jest zatem włóknem, nie pojedynczą funkcją.

## Trzy operacje

### 1. Kompresja semantyczna

\[
C_L:\text{powierzchnia}\to\text{RelationalFrame}.
\]

Usuwa różnice stylistyczne, lecz imprint zachowuje zdanie źródłowe.

### 2. Ugruntowanie

\[
G:\text{RelationalFrame}\to\mathcal P(\text{WorldExperiment}).
\]

Zwraca wszystkie legalne eksperymenty odpowiadające ramie.

### 3. Rafinacja kontekstowa

\[
R_\Gamma(G(q))
\]

wybiera minimalny przekrój potrzebny pytaniu.

## Dekompilacja odpowiedzi

AnswerToken jest renderowany do tekstu, ale wartość, niepewność i certyfikat pozostają osobnymi polami. Renderer nie może zmienić statusu ani liczby.

Dla ugruntowanego podjęzyka:

\[
\operatorname{Parse}(\operatorname{Render}(Q))=Q.
\]

Dla tekstu ogólnego właściwe prawo jest słabsze:

\[
Q\in\operatorname{Parse}(\operatorname{Render}(Q)).
\]

## Idealna kompresja

Bezstratność nie wynika z małego tokenu. Wynika z zachowania:

```text
coarse token
source commitment
fiber address
ordered imprint
residual/debt
```

Usunięcie commitmentu zamienia dokładną dekompresję w zbiór możliwości.
