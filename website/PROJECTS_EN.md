# Agape Logos - Research projects

https://www.agapelogos.pl

## Genesis - how the order of actions becomes memory

Genesis investigates how a minimal system can retain information about the order of events. It begins with two binary coordinates and an additional memory bit. The project asks when applying the same actions in a different order changes the outcome, and how much memory writing this ability requires. Because the model is small, the entire specified class of rules can be examined rather than a few selected examples.

The exhaustive search covers 512 rules. Six rules achieve the lowest writing cost while satisfying the imposed conditions and preserving order dependence. They belong to D4, the known symmetry group of a square. A second experiment studies two coupled registers with shared memory. Cutting their connection, transplanting a state and checking the direction of influence reveal which intermediate component carries the effect. Symbolic calculations and exact checks of 625 states support these results.

The project offers a transparent framework for studying minimal computational memory. Its conclusions are conditional on binary states, central memory, the coupling scheme and a particular cost measure. They do not establish a physical origin of particles. Future work will test larger state alphabets, alternative writing costs and independently selected coupling perturbations to distinguish robust relationships from consequences of the chosen construction.

## FLOW-RETURN-LIFT - mathematical constants, return and memory

FLOW-RETURN-LIFT explores relationships between flow, return to an earlier state and the memory needed for prediction. It asks how familiar mathematical constants and functions arise in simple computational processes. Separate constructions approach e, pi, the golden ratio, sine and cosine without inserting their decimal expansions into the generators. The results follow from specified rules for composing increments, rotating states and updating recurrent memory.

Reproduction checks examine convergence, numerical resolution and clock normalization. They also test which components actually influence the outputs. Replacing the scalar FLOW readout leaves RETURN and LIFT unchanged in one implementation. This intervention helps identify which relationships are causal within the code and which follow from an architecture chosen beforehand. Changing the clock alters the measured return time, making the role of normalization explicit.

The project also distinguishes stored memory, active memory and memory required for prediction. Its scientific value lies in executable constructions and tests that expose their assumptions. The conclusions depend on the algebra, metric, clock and permitted update rules; they do not establish that memory and order alone uniquely determine every constant. The next step is a single frozen mechanism in which retained history affects subsequent flow, followed by interventions on order, timing and representation to test the robustness of its behavior.

## Hysteretic Law Decoder - predicting systems with memory

Hysteretic Law Decoder studies systems whose response depends on both the current input and the path taken to reach it. The same forcing value can produce different outputs because earlier changes leave a memory. The project uses that history to predict subsequent behavior. Its model separates a discrete trajectory, a continuous state and learned weights. Components can be disabled independently to measure their contribution to prediction quality.

Experiments cover five synthetic worlds, trained separately, with 60 forecasts in total. Reproduction checks also repair a comparison model that originally omitted an intercept. After this correction, the full model still performs better in 52 cases, although the advantage is much smaller than the original comparison suggested. These controls distinguish the benefit of the complete representation from the effect of individual mechanisms.

Forecasts assume that future forcing is known: the task is to predict the response to a specified input. Current evidence concerns artificial data and worlds on which the model has already been trained. The project is a prototype for identifying dynamics, with possible applications in signal analysis and control. Its next step is a frozen evaluation on a new measured system and new forcing patterns. Strong reference methods with the same data and tuning budgets are needed to determine when the additional memory representation provides a practical advantage.

## Measured Dynamics - evaluating models on experimental data

Measured Dynamics brings the study of memory and dynamical representations to public Silverbox and Cascaded Tanks measurements. It examines how model selection affects predictions of a real system and when the remaining error justifies an additional descriptive variable. A synthetic Bouc-Wen model provides a controlled comparison. Together, these datasets expose methods to both constructed examples and observations whose details are not defined by the project generator.

For Silverbox, a polynomial NARX model using earlier signal values achieves good results. For Cascaded Tanks, the full variant performs worse than a simpler ablation. Both outcomes remain part of the assessment. A separate procedure tests whether residual error supports an additional axis. It declines to introduce one in the unmodified measurements, while injected signals serve as positive controls. Reproduction checks simulate 15 saved models without repeating the complete selection and training process.

The project's value is methodological: it combines successful predictions, unsuccessful transfer and a mechanism for limiting unnecessary model growth. Its claims concern particular datasets and explicit evaluation conditions. Future work should include an independently measured system, long simulation horizons and computational cost. A decisive question is whether greater complexity delivers repeatable improvements beyond the data used to choose the model, and whether those improvements survive changes in forcing and initialization. Reproducing Silverbox requires obtaining its original dataset separately.

## Dimension Birth Atlas - when a signal needs another dimension

Dimension Birth Atlas asks how many independent rhythms are present in an observed signal. Several visible frequencies may originate from a single process as harmonics of its fundamental rhythm. The project seeks to distinguish that situation from an additional, independent phase. Here, the birth of a dimension means expanding the model needed to describe the data. It addresses a practical question: how can hidden components be inferred from a limited observation?

The method examines unexplained residuals, checks consistency between local representations and evaluates predictions on a reserved part of the signal. It also accounts for harmonic relationships. In repeated synthetic experiments, it retains one dimension for shared harmonics and identifies two dimensions for a quasiperiodic pair. The package includes mathematical controls and software tests. Ambiguous cases can remain unresolved instead of forcing a confident answer.

Its potential contribution is an explicit decision procedure for adding a component or improving the description of an existing one. Current evidence covers a limited family of generated signals. Four independent phases mixed into one channel remain unresolved. The next stage requires real observations, closely spaced frequencies, noise and comparisons with standard analysis methods under the same observation budget. Those tests will establish whether the approach offers a useful advantage in practical dynamical identification.

## Atomic Multiview - recognizing the same element across representations

Atomic Multiview investigates whether the same object can be recognized through different sets of properties. Its experimental material comprises records for 93 chemical elements, organized into distinct physicochemical representations. Given anonymous records, the model attempts to match entries that refer to the same element. This tests identity across descriptions and addresses a practical integration problem: how can datasets be connected after their shared labels have been removed?

The algorithm learns transformations between representations and evaluates agreement in both directions. It then assigns records one to one. In the reproduced experiment, a final holdout of 20 elements yields matching accuracies of 65%, 70% and 55% for three pairs of views. Reciprocal matching improves two results compared with a directional cost alone. Development, validation and final test records are separated, allowing the evaluation procedure to be inspected.

Electronic configurations and known elemental properties are supplied as inputs. The result therefore concerns recognition and representation matching, rather than deriving atomic structure. A possible application is integrating datasets that describe the same objects through different measurements. Current evidence is limited by the small final holdout and features shared between some views. Repeated splits, missing data, noise and equally tuned reference methods are needed before the size and scope of any practical advantage can be established.

## Molecular Shape Transfer - transferring interaction curves between molecules

Molecular Shape Transfer tests whether an interaction energy curve can be transferred between molecular pairs after rescaling. A water dimer supplies the reference shape. Its normalized curve is used to predict energies in other systems, exploring how much structure different interactions share. The algorithm is small and transparent, making both its successful behavior and its limitations directly inspectable.

The model receives the target system's equilibrium energy and corresponding distance. It then predicts the remaining curve shape from those anchors. Evaluation uses S66x8 reference calculations from quantum chemistry. For five selected systems with hydrogen bonds, mean relative absolute error is approximately 1.9%. Across all 12 new or stress systems, the mean increases to approximately 14.2%, with substantially larger errors for some dispersion interactions. These results show that transfer quality depends strongly on the interaction family.

The project can serve as a compact benchmark for transferring information between related molecular systems. Its task is shape prediction with supplied anchors, so it does not calculate the complete energy surface from first principles. Further work should cover the full reference collection, hold out entire molecular families and evaluate energy derivatives associated with forces. Comparisons must receive the same input information. The key question is how much predictive value remains once target anchors and family selection are accounted for.

## Memory Tomograph - reconstructing hidden structure from boundary responses

Memory Tomograph investigates what can be learned about a system's interior from responses to external stimulation. Inputs and outputs are accessible while internal connections remain hidden. The project studies responses across multiple delays and controlled clamping of selected channels. It uses this information to identify pairs and larger groups, distinguishing passive observation from interventions that change how the system operates.

Within the specified synthetic hierarchy, all 27 evaluated pairings and macrogroupings are recovered, including after port labels are permuted. A separate control reveals a serious weakness in the global classifier: correct classifications fall from 31 out of 31 to 10 out of 31 after relabeling the same ports. Pairing and grouping remain correct. The package retains this counterexample so that local reconstruction and global interpretation can be assessed separately.

The research value lies in testing the limits of identifying hidden structure from behavior. The setup supports comparisons between experimental queries and clarifies when observations contain enough information for reconstruction. Current results concern a constructed hierarchy of eight channels grouped into four pairs and two larger groups. Further work must remove dependence on label and orientation conventions, then test noise, independently generated structures and stronger comparison methods. The resulting evidence will determine whether the approach can support practical identification of partially observed dynamical networks.

## QED One-Loop - auditing numerical quantum electrodynamics

QED One-Loop is a numerical demonstrator of the one-loop correction to the interaction between an electron and a photon. It uses standard quantum electrodynamics and Dirac algebra to examine whether the calculation respects the required mathematical relations. The aim is to establish a transparent reference for experiments with information representation. A central question concerns which properties survive a change of description and which change when part of the information is discarded.

The reproduced calculation evaluates the integral at 38,016 quadrature points. Checks cover the Ward identity, transversality, and reconstruction in a basis of eight tensors. Small residuals support the internal consistency of this implementation under its chosen numerical and regulator settings. A separate experiment shows how removing one information channel reduces the observed rank from eight to seven. Restoring that channel recovers the full rank.

The package also retains a negative result for a proposed connection between model layers and zeta zeros: their canonical ordering did not outperform the compared assignments. Its scientific value lies in reproducible calculations and explicit limits on interpretation. The project is a computational benchmark within an assumed physical theory. Further work should compare an independent implementation and analytical results, and examine convergence and regulator dependence before advancing new physical claims.

## MRK-RIL - a relational language and adapter compiler

MRK-RIL investigates whether different models can share a language of actions while retaining a precise meaning for each operation. The project includes a syntax, interpreter, and adapter compiler that connect this language to specific systems. Its basic actions concern routing, recording changes, and switching representations. Types check whether an operation fits the selected object and its available connections. Similarity between descriptions can therefore be examined through execution and observable consequences.

In a controlled five-state automaton, all 63 tested action sequences were executed correctly. Further checks cover incorrect ports, hidden state renaming, damaged transitions, calibration isolation, and preserved observations after a representation change. These results establish functionality for the tested finite system. The current equivalence checker, however, requires the same number of states and a bijection. It therefore rejects some machines that have identical observable behaviour.

The project's research value lies in making portability claims operational and testable. Historical attempts to transfer a mechanism to EEG, proteins, and a water model did not demonstrate gains over the chosen persistence baseline. Further work should compare minimized automata and evaluate an independent adapter with predefined observables and stronger reference methods. The package provides an executable environment for distinguishing a common descriptive language from an empirically shared mechanism, with both successful checks and failed transfers retained.

## Nonlinear grammar - inducing and composing transformation rules

This project studies how examples of state changes can identify a simple mathematical rule and how that rule can enter a larger library of transformations. Its starting point is a restricted class of small, sparse polynomials with rational coefficients. A rule changes one coordinate using other coordinates, which allows both execution and inversion to be checked. A registry records each rule's origin and composition history. A companion module tests whether local descriptions agree on shared events.

In a controlled example with coefficient 3/7, the system recovered the relevant argument, polynomial degree, and transformation. It predicted all 12 held-out points correctly and inverted all 12 results. These points were excluded from candidate selection. Additional local-to-global checks illustrate why combining local views requires compatible overlaps and information about what each view omits.

The implementation remains a research prototype with a documented composition bug: six of 18 substitution cases fail. A rule classified as new is only unexplained within the available library and search budget; this is not a proof of absolute irreducibility. The next steps are to repair composition, separate selection from evaluation throughout the pipeline, and test noisy observations and unfamiliar overlapping regions. Its scientific potential is the explicit study of how a usable transformation language grows while keeping its limitations inspectable.

## Relational streams - recovering structure from events

How much of a system's structure can be recovered from sequences of observations? This project analyses sessions of events to reconstruct a transition graph, a specified discrete geometry, and stable loops. It also examines the transport of a single bit: how a binary attribute changes while the system is traversed. The algorithm receives state identifiers, session boundaries, and paired bit values, but no explicit graph or labels identifying session types.

Re-running the evaluator reproduces the predictions for all 24 archived synthetic worlds byte for byte. Interventions in one controlled world help identify what the method uses. A consistent renaming of states preserves the result. Shuffling event order destroys the stable relation. Shuffling only the bits preserves the recovered geometry but removes reliable bit transport. These controls distinguish the recovery of transitions from the recovery of information carried along a path.

All tested worlds nevertheless come from one designed generator family. Persistent state identity across sessions is another important input: the system is given mutually consistent identifiers. Further evaluation should use independent generators, continuous observations without ready-made labels, and strong transition-model baselines. The research value is a testable account of which relational properties depend on order, naming, and paired information. It does not yet establish equivalent reconstruction from unrestricted real-world signals.

## RNQL - typed questions and accountable interpretation

RNQL studies how a sentence can become an explicitly defined operation: what a question means, which context it requires, and when it can be executed. The project combines a parser for a restricted Polish sublanguage, a grammar specification, typed operators, and profiles of word usage. Its aim is an interpretation process that can be inspected step by step. A proposed meaning rule must satisfy checks against the task and available execution evidence before it is promoted.

The current gate evaluates 12 candidate rules or aliases. None satisfies every condition for promotion: seven receive ROUTE and five receive BLOCK. A controlled English example nevertheless passes parsing, rendering, parsing again, and execution of its explicit operator witness. The public Polish demonstration uses six synthetic sentences. These results establish functionality within the designed language while making the boundary between predefined interpretation and newly supported meaning visible.

The grammatical-profile experiments use annotated syntactic roles and a closed vocabulary. Prime-number encoding provides reversible feature addresses; it does not derive natural meaning from the primes. The research potential concerns transparent links between grammar, context, and action. The next step is a well-defined task family with ambiguity, previously unseen sentences, and a strong lexical baseline, measuring both correct execution and appropriate requests for clarification.

## RNQL Developmental - learning actions in context

RNQL Developmental studies how actions can be identified from movement traces and state changes. Context is central: an apparently similar relation may produce different consequences depending on the starting point or preceding actions. The project contains two experimental branches. One recognises gestures in a synthetic world with 625 states; the other constructs a partial atlas in which a common reference point need not exist. Both examine when an additional description of state becomes necessary.

Re-running the complete frozen version 0.9 experiment reproduces its entire result object, including 71 transitions, 142 endpoint states, and six cases without a common centre. This establishes reproducibility for that world and protocol. The construction nevertheless assumes a restricted model family: primitive periods are drawn from 3, 4, and 5, and the relation-splitting scheme is predefined.

The scientific question is whether adding context improves prediction of action outcomes and separates cases that otherwise appear identical. Transfer to measured data remains unverified. The accompanying sound recording is generated from the model, not an independent physiological measurement. Further work should introduce different periods and geometry, compare classical state models, and test unseen future trajectories. Such experiments would distinguish useful predictive memory from a representation that mainly recovers the assumptions built into its generator.

## Twin primes - structure, gaps, and memory

This project studies prime-number structure through pairs surrounding multiples of six. For 6k−1 and 6k+1, it records two bits indicating primality. A twin-prime pair receives code 11, while two composite endpoints receive code 00; the pair 3 and 5 is a separate exception. Primality is supplied by a sieve. The representation then supports analysis of order, neighbourhoods, and distances between events. The “number DNA” metaphor refers to this recorded structure and the history of transformations applied to it.

Verification covers one million cells and a multilayer selection rule compared with 20 order shuffles. The rising proportion of twin pairs in deeper layers is largely explained by selection itself. This motivates a sharper question: which information remains beyond sieving constraints, local density, and the selection procedure? Retaining gap lengths and range boundaries makes deletion of empty cells reversible.

Sequence experiments are accompanied by checks of mathematical gate models and explicit counterexamples. The suggested analogy with a semiconductor gate remains a hypothesis requiring a defined physical observable and a measured response. Current value lies in reproducible hypothesis testing and accounting for information lost through compression. The next stage should freeze a residual-structure statistic, evaluate new numerical ranges, and compare suitable controls before making predictive or physical claims.

## Local and global - composing a shared structure from parts

This project examines how local descriptions can determine a larger object and why relations between parts matter. It uses a controlled mathematical setting: directly counting points on three elliptic curves over finite fields and constructing a description of their combined object. Local memory takes the form of a short recurrence for subsequent counts. Combining the recurrences requires contributions associated with individual parts, pairs, and the full triple. This makes the information needed at the global level explicit.

In a separate forecasting check, parameters were inferred only from the first four local counts for each curve. The resulting model predicted the next three global cardinalities with zero integer error. Coordinate-change checks tested whether the outcome depended on the underlying structure or its representation. An additional counterexample showed that spectral reciprocity alone does not ensure a positive mathematical form.

The package is an executable benchmark of established algebraic constructions. The product rule for global cardinalities is imposed by the generator. Its value lies in making a local-to-global intuition precise: reconstruction requires suitable data, compatibility, and the correct composition rule. Further experiments should distinguish disjoint sums, products, and constructions with dependencies, and identify cases where the available observations do not determine the whole uniquely. The current finite example does not provide a proof concerning the classical Riemann hypothesis.

