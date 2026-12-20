> Bradley–Terry model with a linear utility u(mathbf x)=mathbf w^topmathbf x. Logistic regression on feature differences with an L2 prior (precision alpha);

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.LinearBT.html

# easyiec.preference.LinearBT

classeasyiec.preference.LinearBT(*alpha=1.0*, *iters=50*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/preference/models.html#LinearBT)

Bases: [`PreferenceModel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.PreferenceModel.html#easyiec.preference.PreferenceModel)

Bradley–Terry model with a linear utility $u(\mathbf x)=\mathbf w^\top\mathbf x$.

Logistic regression on feature differences with an L2 prior (precision `alpha`); the Laplace approximation of the posterior gives the predictive standard deviation $\sqrt{\mathbf x^\top\Sigma\mathbf x}$.

## Examples using `easyiec.preference.LinearBT`

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons
