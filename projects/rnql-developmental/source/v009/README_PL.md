# RNQL_DEVELOPMENTAL_LOCAL_ZERO_FIBER_LEARNER_v0.9

## Cel

Bramka sprawdza, czy learner może zbudować relacyjny atlas bez dwóch dawnych podpórek:

- wspólnego punktu spoczynku ruchu;
- pełnego pokrycia mapy stanów.

Dodatkowo jedna powierzchniowa relacja ma dwa różne returny. Model musi sam rozszczepić jej włókno, zamiast otrzymać gotową etykietę kontekstu.

## Wynik

```text
synthetic gate                         PASS
real measured signal claim            BLOCK

training streams                       110
training samples                      2369
curvature-closed episodes              181
shared spatial rest point              none
relation-local zero cells              181/181 unique
energy margins                         567..3591

state quotient                          54 states
full latent atlas                       60 states
missing training cells                   6

coarse motor relations                   3
autonomously split relations             1
predictive returns                       3 and 12
primitive atlas orders                   3,4,5
observer chart order                     2

holdout episodes                        71/71
holdout endpoints                      142/142
holdout transitions                     71/71
contextual variants                      8/8
missing centers                          6/6 exact
```

## Lokalna sekcja zerowa

Nie ma jednego globalnego punktu spoczynku. Każda relacja dostaje własną sekcję referencyjną:

\[
E_k=\|\Delta u_k\|_\infty^2,
\]

\[
E_k-E_{k-1}>0,
\qquad
E_{k+1}-E_k<0.
\]

Jest to jedyny wewnętrzny punkt, w którym prąd zmiany energii przechodzi z dodatniego na ujemny z dodatnim marginesem.

To lokalne zero jest analogią konstrukcyjną do dojrzałego `zero-cell descriptor` z toru RH, lecz nie jest zerem `ξ(s)`, osią krytyczną ani dowodem RH.

## Autonomiczne rozszczepienie relacji

Jeden signed curvature word tworzy powierzchniowo jeden token ruchu. Jego partial map ma jednak orbity o długościach:

\[
3\quad\text{i}\quad12.
\]

Dlatego token jest predykcyjnie za gruby:

\[
r\rightsquigarrow\{r_3,r_{12}\}.
\]

Dopiero po odzyskaniu atlasu model znajduje regułę kontekstu:

\[
q_3\in\{0,1\}\Rightarrow\Delta=(1,0,0),
\]

\[
q_3\in\{2,3,4\}\Rightarrow\Delta=(1,1,0).
\]

To jest wykonywalny przykład relacji, której wnętrze zaczyna zawierać więcej generatorów przewidywania, bo jedno powierzchniowe pojęcie nie zamyka przyszłości.

## Pamięć relacji

Rdzeń relacji nie zmienia się. Rośnie jej append-only włókno realizacji:

\[
\mathcal M_{n+1}(r)=\mathcal M_n(r)\cup\{o_{n+1}\}.
\]

Każde wystąpienie zachowuje własny local-zero frame, stan kontekstu, czas, margines, delta oraz imprint.

## Realny sygnał

Pakiet wykonuje diagnostykę ciągłego WAV z archiwum projektu, ale plik jest wygenerowaną sonifikacją. Dla mierzonego sygnału MIT-BIH źródło jest zarejestrowane, lecz bajty nie są dołączone. Dlatego:

```text
project WAV diagnostic    ROUTE
measured-signal claim     BLOCK
```

Model **nie ma jeszcze potwierdzonej zdolności pracy z prawdziwym sygnałem**. Do tego potrzebny jest osobny source-locked, leave-record/subject-out eksperyment.

## Uruchomienie

```bash
python -m venv .venv
.venv/bin/python -m pip install dist/rnql_developmental_local_zero_fiber_learner-0.9.0-py3-none-any.whl
.venv/bin/rnql-local-zero witness --root .
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\dist\rnql_developmental_local_zero_fiber_learner-0.9.0-py3-none-any.whl
.\.venv\Scripts\rnql-local-zero.exe witness --root .
```

## Dokumentacja

- `spec/LOCAL_ZERO_FIBER_CONTRACT_v0_9.md` — kontrakt normatywny;
- `docs/RH_GENEALOGY_LOCAL_ZERO_PL.md` — ciągłość z projektami RH;
- `docs/MINIMALNA_RELACJA_WLASNE_ZERO_PL.md` — własne zero i rozszczepienie włókna;
- `docs/PRAWDZIWY_SYGNAL_WERDYKT_PL.md` — uczciwa granica realnego sygnału;
- `docs/KOD_I_STRUKTURA_PL.md` — kod;
- `reports/results.json` — pełny wynik maszynowy.
