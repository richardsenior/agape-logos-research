# Hysteretic Law Decoder - predicting systems with memory

Hysteretic Law Decoder studies systems whose response depends on both the current input and the path taken to reach it. The same forcing value can produce different outputs because earlier changes leave a memory. The project uses that history to predict subsequent behavior. Its model separates a discrete trajectory, a continuous state and learned weights. Components can be disabled independently to measure their contribution to prediction quality.

Experiments cover five synthetic worlds, trained separately, with 60 forecasts in total. Reproduction checks also repair a comparison model that originally omitted an intercept. After this correction, the full model still performs better in 52 cases, although the advantage is much smaller than the original comparison suggested. These controls distinguish the benefit of the complete representation from the effect of individual mechanisms.

Forecasts assume that future forcing is known: the task is to predict the response to a specified input. Current evidence concerns artificial data and worlds on which the model has already been trained. The project is a prototype for identifying dynamics, with possible applications in signal analysis and control. Its next step is a frozen evaluation on a new measured system and new forcing patterns. Strong reference methods with the same data and tuning budgets are needed to determine when the additional memory representation provides a practical advantage.

https://www.agapelogos.pl
