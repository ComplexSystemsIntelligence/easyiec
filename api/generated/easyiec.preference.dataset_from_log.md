> Item matrix and index pairs from a SessionLog. Individual → 1-D array (e.g. normalized genome or phenotype features).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.dataset_from_log.html

# easyiec.preference.dataset_from_log

easyiec.preference.dataset_from_log(*log*, *vectorize*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/preference/models.html#dataset_from_log)

Item matrix and index pairs from a [`SessionLog`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.SessionLog.html#easyiec.core.SessionLog).

Parameters:

**log**`SessionLog`

**vectorize**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)

`Individual→1-Darray` (e.g. normalized genome or phenotype features).

Returns:

**ids**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int), `X`[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `pairs`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` ([`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float))
