> Evaluators: people, simulated users, metrics, LLM judges, panels and hybrids. Simulated users, metric evaluators, LLM and VLM judges and their API clients, panels, hybrid escalation, verbal steering, people.

Source: https://complexsystemsintelligence.github.io/easyiec/api/evaluators.html

# Evaluators

Evaluators: people, simulated users, metrics, LLM judges, panels and hybrids.

Simulated users, metric evaluators, LLM and VLM judges and their API clients, panels, hybrid escalation, verbal steering, people.

## Classes

| [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)() | Base class: `evaluate(query)->Feedback`. |
|---|---|
| [`CallbackEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.CallbackEvaluator.html#easyiec.evaluators.CallbackEvaluator)(fn[, name, human]) | Wrap a function `query->Feedback` (custom GUIs, web services, experiments). |
| [`MetricEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MetricEvaluator.html#easyiec.evaluators.MetricEvaluator)(problem, metric[, name, ...]) | Deterministic evaluator from a numeric criterion (computational aesthetics, KPIs). |
| [`RecordingEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.RecordingEvaluator.html#easyiec.evaluators.RecordingEvaluator)(inner) | Pass-through that records every query–answer pair (for replays and audits). |
| [`ReplayEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.ReplayEvaluator.html#easyiec.evaluators.ReplayEvaluator)(feedbacks[, name]) | Answer queries from a recorded list (deterministic re-runs and tests). |
| [`SimulatedUser`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.SimulatedUser.html#easyiec.evaluators.SimulatedUser)(problem[, target, noise, ...]) | A user model with a hidden target. |
| [`LLMJudge`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)(client[, problem, goal, criteria, ...]) | An LLM/VLM acting as the evaluator of an IEC session. |
| [`MockJudgeClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)([scorer, score_on, noise, ...]) | Scorer-driven fake LLM. |
| [`AnthropicClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.AnthropicClient.html#easyiec.evaluators.AnthropicClient)([model, api_key, ...]) | Claude through the Anthropic Messages API. |
| [`OpenAIClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.OpenAIClient.html#easyiec.evaluators.OpenAIClient)([model, api_key, base_url, ...]) | OpenAI Chat Completions (and compatible endpoints through `base_url`). |
| [`GeminiClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.GeminiClient.html#easyiec.evaluators.GeminiClient)([model, api_key, base_url, ...]) | Google Gemini `generateContent` with inline PNG data and JSON responses. |
| [`OllamaClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.OllamaClient.html#easyiec.evaluators.OllamaClient)([model, base_url, temperature]) | A local model served by Ollama (`http://localhost:11434`). |
| [`CachedClient`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.CachedClient.html#easyiec.evaluators.CachedClient)(inner[, path]) | Disk cache in front of any client: identical requests are answered from file. |
| [`Panel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)(members[, weights, method, name]) | Ask several evaluators and aggregate. |
| [`PersonaPanel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.PersonaPanel.html#easyiec.evaluators.PersonaPanel)(client, personas, *[, problem, ...]) | A panel of LLM judges sharing one client but differing in persona. |
| [`EscalationEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator)(ai, human, *[, policy, ...]) | Answer with an AI evaluator; escalate uncertain queries to a person. |
| [`HumanProxy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.HumanProxy.html#easyiec.evaluators.HumanProxy)() | Stands for a person in an event-driven front end: raises `NeedsHuman`. |
| [`ConsoleEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.ConsoleEvaluator.html#easyiec.evaluators.ConsoleEvaluator)([problem, image_size, ...]) | Terminal front end: saves the gallery as a PNG and reads the answer from `input()`. |
| [`VerbalSteering`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.VerbalSteering.html#easyiec.evaluators.VerbalSteering)(problem[, client, step, ...]) | Convert comments into unit-cube directions. |

## Functions

| [`feedback_from_scores`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.feedback_from_scores.html#easyiec.evaluators.feedback_from_scores)(query, scores, evaluator, *) | Answer `query`from perceived scores `{id:scorein[0,1]}`. |
|---|---|
| [`make_crowd`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd)(problem[, n, spread, ...]) | Heterogeneous simulated users whose targets scatter around a common one. |
| [`make_client`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_client.html#easyiec.evaluators.make_client)([provider, model, cache]) | Create a client: `make_client("anthropic","claude-haiku-5-5",cache=".cache")`. |
| [`kendall_w`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.kendall_w.html#easyiec.evaluators.kendall_w)(rank_matrix) | Kendall's coefficient of concordance of `m` rankers × `n` items (ranks 1..n). |
| [`disagreement`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.disagreement.html#easyiec.evaluators.disagreement)(query, a, b) | Protocol-aware disagreement in `[0,1]` between two answers to `query`. |
