> Nonlinear Bradley–Terry model on random Fourier features (Rahimi and Recht, 2007). Approximates an RBF kernel with length-scale lengthscale; cheap enough to refit after every query in long sessions.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.KernelBT.html

# easyiec.preference.KernelBT

classeasyiec.preference.KernelBT(*n_features=200*, *lengthscale=0.3*, *alpha=1.0*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/preference/models.html#KernelBT)

Bases: [`LinearBT`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.LinearBT.html#easyiec.preference.LinearBT)

Nonlinear Bradley–Terry model on random Fourier features (Rahimi and Recht, 2007).

Approximates an RBF kernel with length-scale `lengthscale`; cheap enough to refit after every query in long sessions.

## Examples using `easyiec.preference.KernelBT`

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons
