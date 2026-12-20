> The EASY-IEC algorithm of the MATLAB toolbox (Madár, Abonyi and Szeifert, 2005). Reconstructed from the toolbox documentation: real-coded chromosomes with one vector of strategy parameters (devi) per individual, initialized as…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.EasyIEC.html

# easyiec.strategies.EasyIEC

classeasyiec.strategies.EasyIEC(*pop_size=9*, *protocol=None*, *n_select=None*, *init_chrom=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/evolutionary.html#EasyIEC)

Bases: [`InteractiveES`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveES.html#easyiec.strategies.InteractiveES)

The EASY-IEC algorithm of the MATLAB toolbox (Madár, Abonyi and Szeifert, 2005).

Reconstructed from the toolbox documentation: real-coded chromosomes with one vector of strategy parameters (`devi`) per individual, initialized as `(UB-LB)/sqrt(nvar)/2` around an initial chromosome. The operator marks *parents* (selected once) and *offspring to keep* (selected twice; carried over unchanged); the rest of the next generation is produced from the parents by recombination and self-adaptive Gaussian mutation. Use `feedback.selected` for parents and `feedback.keep` for the kept ones.

## Examples using `easyiec.strategies.EasyIEC`

!

[Everything is logged: genealogy, lineage and the map of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_04_session_log.html)

Everything is logged: genealogy, lineage and the map of a session

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users

!

[PID tuning by looking at step responses](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_01_pid_tuning.html)

PID tuning by looking at step responses
