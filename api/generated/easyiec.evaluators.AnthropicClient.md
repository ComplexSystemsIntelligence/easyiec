> Claude through the Anthropic Messages API. Model ID (default claude-sonnet-5-5; claude-haiku-5-5 is the low-cost option, claude-opus-5-5 the strongest general model).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.AnthropicClient.html

# easyiec.evaluators.AnthropicClient

classeasyiec.evaluators.AnthropicClient(*model='claude-sonnet-5-5'*, ***, *api_key=None*, *api_version='2026-10-21'*, *effort='low'*, *structured=True*, *base_url='https://api.anthropic.com'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/llm/clients.html#AnthropicClient)

Bases: `LLMClient`

Claude through the Anthropic Messages API.

Parameters:

**model**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Model ID (default `claude-sonnet-5-5`; `claude-haiku-5-5` is the low-cost option, `claude-opus-5-5` the strongest general model).

**api_key**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Default `ANTHROPIC_API_KEY`.

**api_version**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

`anthropic-version` header. With `2026-10-21` the sampling parameters (temperature, top_p, top_k) no longer exist, so the client never sends them; diversity of repeated judgments comes from presentation permutations instead.

**effort**{“low”, “medium”, “high”, “xhigh”, “max”}, `optional`

`output_config.effort` (thinking effort on models that support it).

**structured**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Send the JSON schema as `output_config.format` (structured outputs).

**base_url**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

## Examples using `easyiec.evaluators.AnthropicClient`

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session

!

[Validating Claude as a judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_02_validation_study.html)

Validating Claude as a judge

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
