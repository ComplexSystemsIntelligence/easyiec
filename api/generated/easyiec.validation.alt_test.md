> The alternative annotator test. {annotator: {item: label}} with at least three annotators recommended. Cost–benefit margin (0.2 experts, 0.15 skilled, 0.1 crowd workers, as suggested by Calderon et al., 2025).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.alt_test.html

# easyiec.validation.alt_test

easyiec.validation.alt_test(*humans*, *llm*, ***, *epsilon=0.15*, *q=0.05*, *metric='accuracy'*, *test='auto'*, *omega_threshold=0.5*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/inference.html#alt_test)

The alternative annotator test.

Parameters:

**humans**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{annotator:{item:label}}` with at least three annotators recommended.

**llm**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{item:label}`.

**epsilon**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Cost–benefit margin (0.2 experts, 0.15 skilled, 0.1 crowd workers, as suggested by Calderon et al., 2025).

**q**[`float`](https://docs.python.org/3/builtins/functions.html#float)

False-discovery rate of the Benjamini–Yekutieli correction.

**metric**{“accuracy”, “rmse”} `or`[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)

Alignment of one label with the labels of the remaining annotators: share of exact matches, negative RMSE, or `f(label,other_labels)->score` (larger is better).

**test**{“auto”, “t”, “wilcoxon”}

One-sided paired t-test, or Wilcoxon signed-rank (`auto`: Wilcoxon for fewer than 30 items).

## Examples using `easyiec.validation.alt_test`

!

[May the AI replace the annotators? The alt-test and prediction-powered inference](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_03_alt_test_ppi.html)

May the AI replace the annotators? The alt-test and prediction-powered inference
