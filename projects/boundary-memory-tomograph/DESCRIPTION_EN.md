# Memory Tomograph - reconstructing hidden structure from boundary responses

Memory Tomograph investigates what can be learned about a system's interior from responses to external stimulation. Inputs and outputs are accessible while internal connections remain hidden. The project studies responses across multiple delays and controlled clamping of selected channels. It uses this information to identify pairs and larger groups, distinguishing passive observation from interventions that change how the system operates.

Within the specified synthetic hierarchy, all 27 evaluated pairings and macrogroupings are recovered, including after port labels are permuted. A separate control reveals a serious weakness in the global classifier: correct classifications fall from 31 out of 31 to 10 out of 31 after relabeling the same ports. Pairing and grouping remain correct. The package retains this counterexample so that local reconstruction and global interpretation can be assessed separately.

The research value lies in testing the limits of identifying hidden structure from behavior. The setup supports comparisons between experimental queries and clarifies when observations contain enough information for reconstruction. Current results concern a constructed hierarchy of eight channels grouped into four pairs and two larger groups. Further work must remove dependence on label and orientation conventions, then test noise, independently generated structures and stronger comparison methods. The resulting evidence will determine whether the approach can support practical identification of partially observed dynamical networks.

https://www.agapelogos.pl
