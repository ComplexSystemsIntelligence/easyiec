> Mean answer agreement between evaluators. The same queries answered by several evaluators. Symmetric matrix of mean agreements (1 on the diagonal).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.pairwise_agreement_matrix.html

# easyiec.validation.pairwise_agreement_matrix

easyiec.validation.pairwise_agreement_matrix(*records*, *names=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/agreement.html#pairwise_agreement_matrix)

Mean answer agreement between evaluators.

Parameters:

**records**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` (`query`, {name: `Feedback`})

The same queries answered by several evaluators.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Symmetric matrix of mean agreements (1 on the diagonal).
