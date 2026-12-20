> Answer query from perceived scores {id: score in [0, 1]}. select with a free choice picks the top ceil(free_k * n); rate maps scores to the scale (optionally compressed towards the middle, a common rating bias);

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.feedback_from_scores.html

# easyiec.evaluators.feedback_from_scores

easyiec.evaluators.feedback_from_scores(*query*, *scores*, *evaluator*, ***, *free_k=0.3333333333333333*, *tie_threshold=0.0*, *rating_compression=0.0*, *positions=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/base.html#feedback_from_scores)

Answer `query` from perceived scores `{id:scorein[0,1]}`.

`select` with a free choice picks the top `ceil(free_k*n)`; `rate` maps scores to the scale (optionally compressed towards the middle, a common rating bias); `pairs` declares a tie when the score difference is below `tie_threshold`.
