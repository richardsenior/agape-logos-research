# V0.31L — wyniki w skrócie

## Dokładna redukcja

Dla gęstej symetrycznej filtracji \(X_N=\{\pm r_1,\ldots,\pm r_N\}\) blokowy residual nowej pary rozdziela się na:

\[
r_N^{\mathrm C},\qquad r_N^{\Delta}.
\]

Po uwzględnieniu generalized Schur complement:

\[
\boxed{
\mathrm{RH}
\iff
r_N^{\mathrm C},r_N^{\Delta}\ge0
\text{ dla każdego }N.
}
\]

Interpretacja: każda nowa para granic musi mieć dodatnie wnętrze zarówno w kanale wspólnym, jak i różnicowym.

## Wyniki liczbowe

- pełny Gram \(48\times48\): \(\lambda_{min}=0.0114977292\);
- wszystkie causalne residuale: **0.0247021670–0.1024669926**;
- zgodność Cholesky między warstwami: **\(1.86\cdot10^{-16}\)**;
- błąd teleskopowania log det: **\(2.84\cdot10^{-14}\)**;
- pary \(\pm r\), \(r=0.5,\ldots,8\):
  - min kanału wspólnego: **0.0249028333**;
  - min kanału różnicowego: **0.0247594727**;
  - max mieszania po Hadamardzie: **\(2.92\cdot10^{-17}\)**;
- surowa niezgodność niezależnych gauge cech: **do 18.19%**;
- po wyrównaniu unitarnym: **poniżej \(3.3\cdot10^{-15}\)**;
- defekt kompresji \(Q_+\) z V0.31K: **6.0–13.0%**;
- defekt kompresji \(C\): **14.1–34.4%**;
- zgodne przedłużenie \(C\) może nadal dać wyciek portu defektu **0.116796**;
- syntetyczny shell \(\chi=1.05\): ujemny mod **−0.05**, hiperboliczny nadmiar \(a=0.314925\).

## Najważniejszy no-go

Direct limit dodatnich wnętrz jest automatyczny, gdy dodatniość już została wykazana. Nie usuwa więc głównego zobowiązania RH. Aperture-wise kontrakcje spektralne z V0.31K nie są zgodne przy rozszerzaniu horyzontu.

\[
\boxed{\mathrm{RH\_PROVED}=\mathrm{false}}
\]
