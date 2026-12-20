> A panel of LLM judges sharing one client but differing in persona.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.PersonaPanel.html

# easyiec.evaluators.PersonaPanel

classeasyiec.evaluators.PersonaPanel(*client*, *personas*, ***, *problem=None*, *method='borda'*, *name='persona-panel'*, ***judge_kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/panel.html#PersonaPanel)

Bases: [`Panel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)

A panel of LLM judges sharing one client but differing in persona.

```
>>> # PersonaPanel(client, ["a brewmaster", "a process engineer", "a consumer"], goal="...")

```
