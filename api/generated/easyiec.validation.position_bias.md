> Choice rate by display position in a session log, with a χ² test of uniformity. For every answered query of the given kinds the display position of each chosen candidate is counted;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.position_bias.html

# easyiec.validation.position_bias

easyiec.validation.position_bias(*log*, *kinds=('select','best_worst','line')*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/judges.html#position_bias)

Choice rate by display position in a session log, with a χ² test of uniformity.

For every answered query of the given kinds the display position of each chosen candidate is counted; under no position bias the expected rate of a position is proportional to how often it was shown.

## Examples using `easyiec.validation.position_bias`

!

[Auditing a judge before trusting it](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_01_judge_audit.html)

Auditing a judge before trusting it
