# QED One-Loop - auditing numerical quantum electrodynamics

QED One-Loop is a numerical demonstrator of the one-loop correction to the interaction between an electron and a photon. It uses standard quantum electrodynamics and Dirac algebra to examine whether the calculation respects the required mathematical relations. The aim is to establish a transparent reference for experiments with information representation. A central question concerns which properties survive a change of description and which change when part of the information is discarded.

The reproduced calculation evaluates the integral at 38,016 quadrature points. Checks cover the Ward identity, transversality, and reconstruction in a basis of eight tensors. Small residuals support the internal consistency of this implementation under its chosen numerical and regulator settings. A separate experiment shows how removing one information channel reduces the observed rank from eight to seven. Restoring that channel recovers the full rank.

The package also retains a negative result for a proposed connection between model layers and zeta zeros: their canonical ordering did not outperform the compared assignments. Its scientific value lies in reproducible calculations and explicit limits on interpretation. The project is a computational benchmark within an assumed physical theory. Further work should compare an independent implementation and analytical results, and examine convergence and regulator dependence before advancing new physical claims.

https://www.agapelogos.pl
