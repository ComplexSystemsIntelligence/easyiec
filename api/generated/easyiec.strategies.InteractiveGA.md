> Interactive genetic algorithm (IGA; Takagi, 2001). The evaluator chooses (or ranks, rates) candidates;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html

# easyiec.strategies.InteractiveGA

classeasyiec.strategies.InteractiveGA(*pop_size=9*, *protocol=None*, *n_select=None*, *crossover='blx'*, *crossover_rate=0.7*, *sigma=0.08*, *mutation_rate=None*, *elite=1*, *immigrants=0.0*, *sigma_decay=0.97*, *sigma_min=0.01*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/evolutionary.html#InteractiveGA)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive genetic algorithm (IGA; Takagi, 2001).

The evaluator chooses (or ranks, rates) candidates; parents are drawn with probability proportional to their utility, recombined (BLX-α, SBX, arithmetic or uniform crossover) and mutated. Chosen and explicitly *kept* candidates survive unchanged (`elite`), as in Picbreeder, so that good designs are never lost between generations. Works on structured genomes through `problem.representation` as well.

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**n_select**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**crossover**{“blx”, “sbx”, “arithmetic”, “uniform”}

**crossover_rate**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**sigma**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Gaussian mutation step in the unit cube.

**mutation_rate**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Per-gene mutation probability (default: every gene).

**elite**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of top-ranked candidates carried over unchanged (in addition to the ones the evaluator asked to keep).

**immigrants**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Fraction of random newcomers per generation (diversity).

**sigma_decay**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Multiplicative annealing of `sigma` per generation.

## Examples using `easyiec.strategies.InteractiveGA`

!

[A first interactive session: evolving a Julia set](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_01_first_session.html)

A first interactive session: evolving a Julia set

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[Fighting fatigue with a surrogate of the evaluator](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_06_surrogate.html)

Fighting fatigue with a surrogate of the evaluator

!

[The Blind Watchmaker and novelty-filtered galleries](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_07_watchmaker_novelty.html)

The Blind Watchmaker and novelty-filtered galleries

!

[Simulated users: benchmarking with a known ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_01_simulated_users.html)

Simulated users: benchmarking with a known ground truth

!

[An AI judge in the loop: prompts, images and debiasing](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_02_llm_judge.html)

An AI judge in the loop: prompts, images and debiasing

!

[Panels: several evaluators, one decision](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_03_panels.html)

Panels: several evaluators, one decision

!

[Verbal steering: “much brighter, slightly less saturated”](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_05_verbal_steering.html)

Verbal steering: "much brighter, slightly less saturated"

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

!

[Designing a beer fermentation temperature profile](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_03_beer_fermentation.html)

Designing a beer fermentation temperature profile

!

[Fuzzy partitions and robot paths: geometry an expert can judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_04_fuzzy_and_paths.html)

Fuzzy partitions and robot paths: geometry an expert can judge

!

[Tuning an image-segmentation pipeline with a ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_05_segmentation.html)

Tuning an image-segmentation pipeline with a ground truth

!

[Fractals: Julia sets, strange attractors, IFS and flames](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_01_fractals.html)

Fractals: Julia sets, strange attractors, IFS and flames

!

[Artificial life: biomorphs and L-system plants](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_03_artificial_life.html)

Artificial life: biomorphs and L-system plants

!

[Beyond images: melodies and slogans](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_06_music_and_text.html)

Beyond images: melodies and slogans

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
