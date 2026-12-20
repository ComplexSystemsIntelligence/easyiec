> Fitted 2AFC psychometric function (Weibull with lapse rate; Wichmann and Hill, 2001). P(Δ)=tfrac12+(tfrac12-λ)bigl(1-exp(-(Δ/α)^β)bigr) with scale α, shape β and lapse rate λ; P(0)=tfrac12 (guessing) and P(∞)=1-λ.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.PsychometricResult.html

# easyiec.validation.PsychometricResult

classeasyiec.validation.PsychometricResult(*deltas*, *p_correct*, *n*, *alpha*, *beta*, *lapse*, *threshold75*, *accuracy*, *attribute=''*, *raw=<factory>*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/judges.html#PsychometricResult)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Fitted 2AFC psychometric function (Weibull with lapse rate; Wichmann and Hill, 2001).

$P(\Delta)=\tfrac12+(\tfrac12-\lambda)\bigl(1-\exp(-(\Delta/\alpha)^{\beta})\bigr)$ with scale $\alpha$, shape $\beta$ and lapse rate $\lambda$; $P(0)=\tfrac12$ (guessing) and $P(\infty)=1-\lambda$.
