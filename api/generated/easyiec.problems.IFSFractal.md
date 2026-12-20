> Iterated function systems (Hutchinson, 1981; Barnsley, 1988) drawn by the chaos game. Four affine maps w_i(mathbf v)=A_imathbf v+mathbf t_i;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.IFSFractal.html

# easyiec.problems.IFSFractal

classeasyiec.problems.IFSFractal(*n_points=3000*, *n_iter=45*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#IFSFractal)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Iterated function systems (Hutchinson, 1981; Barnsley, 1988) drawn by the chaos game.

Four affine maps $w_i(\mathbf v)=A_i\mathbf v+\mathbf t_i$; linear parts are rescaled to a spectral norm of at most 0.92 to keep the system contractive, and maps are chosen with probability proportional to $|\det A_i|$. Points are coloured by the map that produced them.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fractals.html#IFSFractal.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

## Examples using `easyiec.problems.IFSFractal`

!

[Fractals: Julia sets, strange attractors, IFS and flames](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_01_fractals.html)

Fractals: Julia sets, strange attractors, IFS and flames
