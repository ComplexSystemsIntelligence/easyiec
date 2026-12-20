> Images from compositional pattern-producing networks (Stanley, 2007), as in Picbreeder.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CPPNArt.html

# easyiec.problems.CPPNArt

classeasyiec.problems.CPPNArt[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/generative.html#CPPNArt)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Images from compositional pattern-producing networks (Stanley, 2007), as in Picbreeder.

A fixed-topology CPPN maps pixel coordinates (`x`, `y`, radius, bias and an optional angular input $\sin k\theta$ for `k`-fold symmetry) through two hidden layers of six nodes with evolvable activation functions (sine, cosine, Gaussian, tanh, sigmoid, abs, square, step) to HSV colour. Picbreeder (Secretan et al., 2011) evolved the topology with NEAT; the fixed topology here keeps the genome real-valued, so every strategy of the toolbox (including CMA-ES on ~100 genes) applies.

## Examples using `easyiec.problems.CPPNArt`

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

!

[Generative art: CPPNs, harmonographs, superformula and cellular automata](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_02_generative_art.html)

Generative art: CPPNs, harmonographs, superformula and cellular automata
