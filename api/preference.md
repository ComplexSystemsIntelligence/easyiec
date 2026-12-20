> Preference learning and aggregation. Bradley-Terry models, Gaussian-process preference learning and rank aggregation. Interface of preference models. LinearBT ([alpha, iters])

Source: https://complexsystemsintelligence.github.io/easyiec/api/preference.html

# Preference learning

Preference learning and aggregation.

Bradley-Terry models, Gaussian-process preference learning and rank aggregation.

## Classes

| [`PreferenceModel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.PreferenceModel.html#easyiec.preference.PreferenceModel)() | Interface of preference models. |
|---|---|
| [`LinearBT`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.LinearBT.html#easyiec.preference.LinearBT)([alpha, iters]) | Bradley–Terry model with a linear utility $u(\mathbf x)=\mathbf w^\top\mathbf x$. |
| [`KernelBT`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.KernelBT.html#easyiec.preference.KernelBT)([n_features, lengthscale, alpha, seed]) | Nonlinear Bradley–Terry model on random Fourier features (Rahimi and Recht, 2007). |
| [`GPPreference`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.GPPreference.html#easyiec.preference.GPPreference)([lengthscale, signal, noise, ...]) | Gaussian-process preference learning with a probit likelihood (Chu and Ghahramani, 2005). |

## Functions

| [`dataset_from_log`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.dataset_from_log.html#easyiec.preference.dataset_from_log)(log, vectorize) | Item matrix and index pairs from a [`SessionLog`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.SessionLog.html#easyiec.core.SessionLog). |
|---|---|
| [`pairs_to_arrays`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.pairs_to_arrays.html#easyiec.preference.pairs_to_arrays)(pairs, m) | Pairs → `(winneridx,loseridx,weights)` arrays, dropping self-pairs. |
| [`bt_scores`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.bt_scores.html#easyiec.preference.bt_scores)(pairs, items[, prior, iters, tol]) | Bradley–Terry strengths by the MM algorithm (Hunter, 2004). |
| [`copeland`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.copeland.html#easyiec.preference.copeland)(pairs, items) | Copeland score: wins minus losses of pairwise majority contests. |
| [`borda`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.borda.html#easyiec.preference.borda)(rankings, items) | Borda count of (possibly partial) rankings; unranked items share the remaining points. |
| [`kemeny`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.kemeny.html#easyiec.preference.kemeny)(rankings, items[, exact_max]) | Kemeny–Young consensus ranking (exact up to `exact_max` items, else Borda + local search). |
| [`elo`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.elo.html#easyiec.preference.elo)(pairs, items[, k, base]) | Sequential Elo ratings (Elo, 1978) in the order the comparisons were made. |
| [`aggregate_rankings`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.aggregate_rankings.html#easyiec.preference.aggregate_rankings)(rankings, items[, ...]) | Consensus order of several rankings (`borda`, `kemeny`, `bt`, `copeland`). |
| [`win_matrix`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.win_matrix.html#easyiec.preference.win_matrix)(pairs, items) | `W[i,j]` = total weight of `items[i]` beating `items[j]`. |
| [`cyclic_triads`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.cyclic_triads.html#easyiec.preference.cyclic_triads)(pairs, items) | Number of intransitive (cyclic) triads and Kendall–Babington Smith consistency ζ. |
