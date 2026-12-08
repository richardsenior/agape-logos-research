# Nonlinear grammar - inducing and composing transformation rules

This project studies how examples of state changes can identify a simple mathematical rule and how that rule can enter a larger library of transformations. Its starting point is a restricted class of small, sparse polynomials with rational coefficients. A rule changes one coordinate using other coordinates, which allows both execution and inversion to be checked. A registry records each rule's origin and composition history. A companion module tests whether local descriptions agree on shared events.

In a controlled example with coefficient 3/7, the system recovered the relevant argument, polynomial degree, and transformation. It predicted all 12 held-out points correctly and inverted all 12 results. These points were excluded from candidate selection. Additional local-to-global checks illustrate why combining local views requires compatible overlaps and information about what each view omits.

The implementation remains a research prototype with a documented composition bug: six of 18 substitution cases fail. A rule classified as new is only unexplained within the available library and search budget; this is not a proof of absolute irreducibility. The next steps are to repair composition, separate selection from evaluation throughout the pipeline, and test noisy observations and unfamiliar overlapping regions. Its scientific potential is the explicit study of how a usable transformation language grows while keeping its limitations inspectable.

https://www.agapelogos.pl
