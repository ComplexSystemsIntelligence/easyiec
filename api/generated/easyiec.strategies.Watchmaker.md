> Dawkins’s Blind Watchmaker scheme (Dawkins, 1986). One parent and pop_size-1 mutated offspring are shown; the evaluator picks one, which becomes the next parent.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Watchmaker.html

# easyiec.strategies.Watchmaker

classeasyiec.strategies.Watchmaker(*pop_size=9*, *protocol=None*, *sigma=0.12*, *adapt=True*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/evolutionary.html#Watchmaker)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Dawkins’s *Blind Watchmaker* scheme (Dawkins, 1986).

One parent and `pop_size-1` mutated offspring are shown; the evaluator picks one, which becomes the next parent. The mutation step shrinks when the parent itself is chosen again (no better variant was offered) and grows when an offspring is chosen (a 1/5-success-rule analogue).

## Examples using `easyiec.strategies.Watchmaker`

!

[The Blind Watchmaker and novelty-filtered galleries](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_07_watchmaker_novelty.html)

The Blind Watchmaker and novelty-filtered galleries

!

[Artificial life: biomorphs and L-system plants](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_03_artificial_life.html)

Artificial life: biomorphs and L-system plants
