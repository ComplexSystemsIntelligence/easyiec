> Bradley–Terry strengths by the MM algorithm (Hunter, 2004). P(isucc j)=π_i/(π_i+π_j). A symmetric prior of prior virtual ties against every other item keeps the estimate finite for items that never lost (or never won).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.bt_scores.html

# easyiec.preference.bt_scores

easyiec.preference.bt_scores(*pairs*, *items*, *prior=0.5*, *iters=200*, *tol=1e-09*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/preference/aggregation.html#bt_scores)

Bradley–Terry strengths by the MM algorithm (Hunter, 2004).

$P(i\succ j)=\pi_i/(\pi_i+\pi_j)$. A symmetric prior of `prior` virtual ties against every other item keeps the estimate finite for items that never lost (or never won). Returns `{item:log-strength}` centred at 0.

## Examples using `easyiec.preference.bt_scores`

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons
