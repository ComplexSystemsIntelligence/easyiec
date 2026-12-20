> Disk cache in front of any client: identical requests are answered from file. Makes experiments reproducible and re-analysable without new API costs.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.CachedClient.html

# easyiec.evaluators.CachedClient

classeasyiec.evaluators.CachedClient(*inner*, *path='.easyiec_cache'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/llm/clients.html#CachedClient)

Bases: `LLMClient`

Disk cache in front of any client: identical requests are answered from file.

Makes experiments reproducible and re-analysable without new API costs. The key is a SHA-256 of the model, the prompt, the image bytes, the schema and `meta['repeat']` (set it to ask the same question again on purpose).

## Examples using `easyiec.evaluators.CachedClient`

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session
