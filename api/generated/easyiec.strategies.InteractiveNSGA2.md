> NSGA-II whose diversity preservation is steered by the evaluator’s choices. For problems with explicit objectives (problem.objectives and problem.objective_senses) an inner NSGA-II (Deb et al., 2002) runs inner_generations…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveNSGA2.html

# easyiec.strategies.InteractiveNSGA2

classeasyiec.strategies.InteractiveNSGA2(*pop_size=8*, *protocol=None*, *n_select=None*, *inner_size=40*, *inner_generations=5*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/multiobjective.html#InteractiveNSGA2)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

NSGA-II whose diversity preservation is steered by the evaluator’s choices.

For problems with explicit objectives (`problem.objectives` and `problem.objective_senses`) an inner NSGA-II (Deb et al., 2002) runs `inner_generations` generations between two interactions. The query shows `pop_size` representatives of the first front; the normalized objective vectors of the chosen ones define a reference point and, as in R-NSGA-II (Deb and Sundar, 2006), the distance to it replaces the crowding distance as the secondary sorting criterion. Objective trade-offs are thus computed numerically while the subjective part of the decision (how the responses look, which compromise is acceptable) stays with the person.

## Examples using `easyiec.strategies.InteractiveNSGA2`

!

[Many objectives, one person: reference-point NSGA-II](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_05_nsga2_reference.html)

Many objectives, one person: reference-point NSGA-II
