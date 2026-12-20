> Clifford and Peter de Jong attractors rendered as log-density images. Clifford: x'=sin(ay)+ccos(ax), y'=sin(bx)+dcos(by); de Jong: x'=sin(ay)-cos(bx), y'=sin(cx)-cos(dy).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.StrangeAttractor.html

# easyiec.problems.StrangeAttractor

classeasyiec.problems.StrangeAttractor(*n_points=4000*, *n_iter=70*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#StrangeAttractor)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Clifford and Peter de Jong attractors rendered as log-density images.

Clifford: $x'=\sin(ay)+c\cos(ax)$, $y'=\sin(bx)+d\cos(by)$; de Jong: $x'=\sin(ay)-\cos(bx)$, $y'=\sin(cx)-\cos(dy)$.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#StrangeAttractor.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

semantic_axes={'brighter':array([0,0,0,0,0,0,0,-1,0,0]),'morecolorful':array([0,0,0,0,0,0,1,0,0,1]),'morecolourful':array([0,0,0,0,0,0,1,0,0,1]),'morecontrast':array([0,0,0,0,0,0,0,1,0,0]),'softer':array([0,0,0,0,0,0,0,-1,0,0])}

`{phrase:directionvectorintheunitcube}` for verbal steering

## Examples using `easyiec.problems.StrangeAttractor`

!

[Fractals: Julia sets, strange attractors, IFS and flames](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_01_fractals.html)

Fractals: Julia sets, strange attractors, IFS and flames
