# Measured Dynamics - evaluating models on experimental data

Measured Dynamics brings the study of memory and dynamical representations to public Silverbox and Cascaded Tanks measurements. It examines how model selection affects predictions of a real system and when the remaining error justifies an additional descriptive variable. A synthetic Bouc-Wen model provides a controlled comparison. Together, these datasets expose methods to both constructed examples and observations whose details are not defined by the project generator.

For Silverbox, a polynomial NARX model using earlier signal values achieves good results. For Cascaded Tanks, the full variant performs worse than a simpler ablation. Both outcomes remain part of the assessment. A separate procedure tests whether residual error supports an additional axis. It declines to introduce one in the unmodified measurements, while injected signals serve as positive controls. Reproduction checks simulate 15 saved models without repeating the complete selection and training process.

The project's value is methodological: it combines successful predictions, unsuccessful transfer and a mechanism for limiting unnecessary model growth. Its claims concern particular datasets and explicit evaluation conditions. Future work should include an independently measured system, long simulation horizons and computational cost. A decisive question is whether greater complexity delivers repeatable improvements beyond the data used to choose the model, and whether those improvements survive changes in forcing and initialization. Reproducing Silverbox requires obtaining its original dataset separately.

https://www.agapelogos.pl
