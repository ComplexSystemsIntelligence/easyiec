> Interactive search strategies (ask–tell). GA, ES, EASY-IEC, Watchmaker, CMA-ES, PSO, DE, MAP-Elites, NoveltyIEC, NSGA-II, preferential BO, sequential line search and gallery, surrogate assistance.

Source: https://complexsystemsintelligence.github.io/easyiec/api/strategies.html

# Interactive strategies

Interactive search strategies (ask–tell).

GA, ES, EASY-IEC, Watchmaker, CMA-ES, PSO, DE, MAP-Elites, NoveltyIEC, NSGA-II, preferential BO, sequential line search and gallery, surrogate assistance.

## Classes

| [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)([pop_size, protocol, n_select, ...]) | Base class of interactive strategies. |
|---|---|
| [`InteractiveGA`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)([pop_size, protocol, ...]) | Interactive genetic algorithm (IGA; Takagi, 2001). |
| [`InteractiveES`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveES.html#easyiec.strategies.InteractiveES)([pop_size, protocol, ...]) | Interactive evolution strategy with self-adaptive step sizes. |
| [`EasyIEC`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.EasyIEC.html#easyiec.strategies.EasyIEC)([pop_size, protocol, n_select, ...]) | The EASY-IEC algorithm of the MATLAB toolbox (Madár, Abonyi and Szeifert, 2005). |
| [`Watchmaker`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Watchmaker.html#easyiec.strategies.Watchmaker)([pop_size, protocol, sigma, adapt]) | Dawkins's *Blind Watchmaker* scheme (Dawkins, 1986). |
| [`RandomSearch`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)([pop_size, protocol, n_select, ...]) | Baseline: a fresh random gallery every generation; remembers the best choice. |
| [`InteractiveCMAES`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES)([pop_size, protocol, ...]) | Interactive covariance matrix adaptation evolution strategy. |
| [`InteractivePSO`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractivePSO.html#easyiec.strategies.InteractivePSO)([pop_size, protocol, ...]) | Interactive particle swarm optimization (IPSO; Madár, Abonyi and Szeifert, 2005). |
| [`InteractiveDE`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE)([pop_size, F, CR, variant, ...]) | Interactive differential evolution with pairwise trial-versus-target duels. |
| [`InteractiveMAPElites`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveMAPElites.html#easyiec.strategies.InteractiveMAPElites)([bins, batch, n_init, ...]) | Interactive MAP-Elites. |
| [`NoveltyIEC`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.NoveltyIEC.html#easyiec.strategies.NoveltyIEC)([pop_size, protocol, n_select, ...]) | Interactive evolution with a novelty filter. |
| [`InteractiveNSGA2`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveNSGA2.html#easyiec.strategies.InteractiveNSGA2)([pop_size, protocol, ...]) | NSGA-II whose diversity preservation is steered by the evaluator's choices. |
| [`PreferentialBO`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html#easyiec.strategies.PreferentialBO)([n_pairs, acquisition, model]) | Preferential Bayesian optimization with duels against the incumbent. |
| [`SequentialLineSearch`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialLineSearch.html#easyiec.strategies.SequentialLineSearch)([n_samples, model]) | Sequential line search (Koyama, Sato, Sakamoto and Igarashi, 2017). |
| [`SequentialGallery`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html#easyiec.strategies.SequentialGallery)([grid, span, model]) | Sequential gallery (Koyama, Sato and Goto, 2020). |
| [`SurrogateAssisted`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SurrogateAssisted.html#easyiec.strategies.SurrogateAssisted)(inner[, n_show, model, ...]) | Wrap a strategy with a preference-model pre-screen. |

## Constants

| [`STRATEGIES`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.STRATEGIES.html#easyiec.strategies.STRATEGIES) | name → class, used by benchmarks and the command line |
|---|---|
