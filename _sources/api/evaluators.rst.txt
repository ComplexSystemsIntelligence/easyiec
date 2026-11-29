Evaluators
==========

.. currentmodule:: easyiec.evaluators

.. automodule:: easyiec.evaluators
   :no-members:

Simulated users, metric evaluators, LLM and VLM judges and their API clients, panels, hybrid escalation, verbal steering, people.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   Evaluator
   CallbackEvaluator
   MetricEvaluator
   RecordingEvaluator
   ReplayEvaluator
   SimulatedUser
   LLMJudge
   MockJudgeClient
   AnthropicClient
   OpenAIClient
   GeminiClient
   OllamaClient
   CachedClient
   Panel
   PersonaPanel
   EscalationEvaluator
   HumanProxy
   ConsoleEvaluator
   VerbalSteering

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   feedback_from_scores
   make_crowd
   make_client
   kendall_w
   disagreement
