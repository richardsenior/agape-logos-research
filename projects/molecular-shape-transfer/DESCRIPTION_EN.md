# Molecular Shape Transfer - transferring interaction curves between molecules

Molecular Shape Transfer tests whether an interaction energy curve can be transferred between molecular pairs after rescaling. A water dimer supplies the reference shape. Its normalized curve is used to predict energies in other systems, exploring how much structure different interactions share. The algorithm is small and transparent, making both its successful behavior and its limitations directly inspectable.

The model receives the target system's equilibrium energy and corresponding distance. It then predicts the remaining curve shape from those anchors. Evaluation uses S66x8 reference calculations from quantum chemistry. For five selected systems with hydrogen bonds, mean relative absolute error is approximately 1.9%. Across all 12 new or stress systems, the mean increases to approximately 14.2%, with substantially larger errors for some dispersion interactions. These results show that transfer quality depends strongly on the interaction family.

The project can serve as a compact benchmark for transferring information between related molecular systems. Its task is shape prediction with supplied anchors, so it does not calculate the complete energy surface from first principles. Further work should cover the full reference collection, hold out entire molecular families and evaluate energy derivatives associated with forces. Comparisons must receive the same input information. The key question is how much predictive value remains once target anchors and family selection are accounted for.

https://www.agapelogos.pl
