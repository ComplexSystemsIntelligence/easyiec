> Initialize a population structure as in the EASY-IEC help. devi = (UB-LB)/sqrt(nvar)/2 for every individual and chrom = init_chrom + randn.* devi (clipped to the bounds;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.compat.popu_init.html

# easyiec.compat.popu_init

easyiec.compat.popu_init(*LB*, *UB*, *nind=9*, *init_chrom=None*, *seed=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/compat/matlab.html#popu_init)

Initialize a population structure as in the EASY-IEC help.

`devi=(UB-LB)/sqrt(nvar)/2` for every individual and `chrom=init_chrom+randn.*devi` (clipped to the bounds; infinite bounds are replaced by ±10 standard deviations around `init_chrom`).

## Examples using `easyiec.compat.popu_init`

!

[From the MATLAB toolbox: the popu workflow](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_05_matlab_workflow.html)

From the MATLAB toolbox: the popu workflow
