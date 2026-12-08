# Relational streams - recovering structure from events

How much of a system's structure can be recovered from sequences of observations? This project analyses sessions of events to reconstruct a transition graph, a specified discrete geometry, and stable loops. It also examines the transport of a single bit: how a binary attribute changes while the system is traversed. The algorithm receives state identifiers, session boundaries, and paired bit values, but no explicit graph or labels identifying session types.

Re-running the evaluator reproduces the predictions for all 24 archived synthetic worlds byte for byte. Interventions in one controlled world help identify what the method uses. A consistent renaming of states preserves the result. Shuffling event order destroys the stable relation. Shuffling only the bits preserves the recovered geometry but removes reliable bit transport. These controls distinguish the recovery of transitions from the recovery of information carried along a path.

All tested worlds nevertheless come from one designed generator family. Persistent state identity across sessions is another important input: the system is given mutually consistent identifiers. Further evaluation should use independent generators, continuous observations without ready-made labels, and strong transition-model baselines. The research value is a testable account of which relational properties depend on order, naming, and paired information. It does not yet establish equivalent reconstruction from unrestricted real-world signals.

https://www.agapelogos.pl
