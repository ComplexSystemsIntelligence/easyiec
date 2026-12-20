> Gaussian-process preference learning with a probit likelihood (Chu and Ghahramani, 2005). Latent utilities fsimGP(0,k) with an RBF kernel; P(mathbf x_vsuccmathbf x_u)=Φbig((f_v-f_u)/(sqrt2σ)big).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.GPPreference.html

# easyiec.preference.GPPreference

classeasyiec.preference.GPPreference(*lengthscale=None*, *signal=1.0*, *noise=0.5*, *optimize=True*, *jitter=1e-06*, *reoptimize_every=5*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/preference/models.html#GPPreference)

Bases: [`PreferenceModel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.PreferenceModel.html#easyiec.preference.PreferenceModel)

Gaussian-process preference learning with a probit likelihood (Chu and Ghahramani, 2005).

Latent utilities $f\sim\mathcal{GP}(0,k)$ with an RBF kernel; $P(\mathbf x_v\succ\mathbf x_u)=\Phi\big((f_v-f_u)/(\sqrt2\sigma)\big)$. The posterior is approximated by Laplace’s method (Newton iterations for the MAP utilities); the length-scale can be chosen by the Laplace evidence.

Parameters:

**lengthscale**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

RBF length-scale (default: `0.3*sqrt(d)` in the unit cube, or chosen from a grid when `optimize=True`).

**signal**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Prior standard deviation of the utility.

**noise**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probit noise $\sigma$.

**optimize**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Select the length-scale by the Laplace approximation of the evidence.

## Examples using `easyiec.preference.GPPreference`

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons
