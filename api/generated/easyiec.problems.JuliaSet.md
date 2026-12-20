> Filled Julia sets zmapsto z^2+c with smooth escape-time colouring. The constant c=r e^iθ is parameterized in polar form;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.JuliaSet.html

# easyiec.problems.JuliaSet

classeasyiec.problems.JuliaSet(*max_iter=150*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#JuliaSet)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Filled Julia sets $z\mapsto z^2+c$ with smooth escape-time colouring.

The constant $c=r e^{i\theta}$ is parameterized in polar form; radii between 0.62 and 0.82 lie near the boundary of the Mandelbrot set, where the connected, intricate Julia sets live.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#JuliaSet.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

semantic_axes={'brighter':array([0.,0.,0.,0.,0.,0.,0.,0.,-1.,0.5]),'closer':array([0,0,1,0,0,0,0,0,0,0]),'colorful':array([0,0,0,0,0,0,1,1,0,0]),'colourful':array([0,0,0,0,0,0,1,1,0,0]),'darker':array([0.,0.,0.,0.,0.,0.,0.,0.,1.,-0.5]),'moredetail':array([0.6,0.,0.3,0.,0.,0.,0.,0.,0.,0.]),'moresaturated':array([0,0,0,0,0,0,0,1,0,0]),'smoother':array([-0.6,0.,0.,0.,0.,0.,0.,-0.5,0.,0.]),'zoom':array([0,0,1,0,0,0,0,0,0,0])}

`{phrase:directionvectorintheunitcube}` for verbal steering

## Examples using `easyiec.problems.JuliaSet`

!

[A first interactive session: evolving a Julia set](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_01_first_session.html)

A first interactive session: evolving a Julia set

!

[Interactive MAP-Elites: a diverse archive instead of one winner](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_04_map_elites.html)

Interactive MAP-Elites: a diverse archive instead of one winner

!

[An AI judge in the loop: prompts, images and debiasing](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_02_llm_judge.html)

An AI judge in the loop: prompts, images and debiasing

!

[Auditing a judge before trusting it](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_01_judge_audit.html)

Auditing a judge before trusting it

!

[Psychometric audit: how small a difference can the judge see?](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_02_psychometric.html)

Psychometric audit: how small a difference can the judge see?

!

[Fractals: Julia sets, strange attractors, IFS and flames](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_01_fractals.html)

Fractals: Julia sets, strange attractors, IFS and flames

!

[Validating Claude as a judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_02_validation_study.html)

Validating Claude as a judge
