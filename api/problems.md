> Library of interactive optimization problems from many application areas. The 25 problems of the package and the registry. SyntheticPreference ([dim, kind, width, seed])

Source: https://complexsystemsintelligence.github.io/easyiec/api/problems.html

# Problems

Library of interactive optimization problems from many application areas.

| name | class | domain |
|---|---|---|
| `synthetic` | [`SyntheticPreference`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference) | benchmark |
| `curve` | [`CurveMatching`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CurveMatching.html#easyiec.problems.CurveMatching) | benchmark |
| `pid` | [`PIDTuning`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PIDTuning.html#easyiec.problems.PIDTuning) | process control |
| `cstr` | [`CSTRControl`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CSTRControl.html#easyiec.problems.CSTRControl) | process control |
| `beer` | [`BeerFermentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.BeerFermentation.html#easyiec.problems.BeerFermentation) | process engineering |
| `fuzzy` | [`FuzzyPartitionDesign`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.FuzzyPartitionDesign.html#easyiec.problems.FuzzyPartitionDesign) | fuzzy modelling |
| `path` | [`PathPlanning`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PathPlanning.html#easyiec.problems.PathPlanning) | robotics |
| `photo` | [`ImageEnhancement`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageEnhancement.html#easyiec.problems.ImageEnhancement) | image processing |
| `segmentation` | [`ImageSegmentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation) | image processing |
| `julia` | [`JuliaSet`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.JuliaSet.html#easyiec.problems.JuliaSet) | generative art |
| `attractor` | [`StrangeAttractor`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.StrangeAttractor.html#easyiec.problems.StrangeAttractor) | generative art |
| `ifs` | [`IFSFractal`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.IFSFractal.html#easyiec.problems.IFSFractal) | generative art |
| `flame` | [`FractalFlame`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.FractalFlame.html#easyiec.problems.FractalFlame) | generative art |
| `cppn` | [`CPPNArt`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CPPNArt.html#easyiec.problems.CPPNArt) | generative art |
| `harmonograph` | [`Harmonograph`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Harmonograph.html#easyiec.problems.Harmonograph) | generative art |
| `biomorph` | [`Biomorph`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Biomorph.html#easyiec.problems.Biomorph) | artificial life |
| `lsystem` | [`LSystemPlant`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.LSystemPlant.html#easyiec.problems.LSystemPlant) | artificial life |
| `automaton` | [`CellularAutomaton`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CellularAutomaton.html#easyiec.problems.CellularAutomaton) | complex systems |
| `supershape` | [`SuperShape`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SuperShape.html#easyiec.problems.SuperShape) | graphic design |
| `palette` | [`ColorPalette`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ColorPalette.html#easyiec.problems.ColorPalette) | graphic design |
| `chart` | [`ChartStyle`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChartStyle.html#easyiec.problems.ChartStyle) | data visualization |
| `face` | [`ChernoffFace`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChernoffFace.html#easyiec.problems.ChernoffFace) | human perception |
| `graph` | [`GraphLayout`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.GraphLayout.html#easyiec.problems.GraphLayout) | network science |
| `melody` | [`Melody`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Melody.html#easyiec.problems.Melody) | music |
| `slogan` | [`TextDesign`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.TextDesign.html#easyiec.problems.TextDesign) | communication |

The 25 problems of the package and the registry.

## Classes

| [`SyntheticPreference`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)([dim, kind, width, seed]) | A hidden utility over $[0,1]^d$for fast algorithm benchmarks. |
|---|---|
| [`CurveMatching`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CurveMatching.html#easyiec.problems.CurveMatching)([n_harmonics, seed]) | Match a hidden target curve; the phenotype is a plotted Fourier series. |
| [`PIDTuning`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PIDTuning.html#easyiec.problems.PIDTuning)([K, tau, theta, dt, horizon, u_limit]) | PID control of a first-order-plus-dead-time process $G(s)=Ke^{-\theta s}/(\tau s+1)$. |
| [`CSTRControl`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CSTRControl.html#easyiec.problems.CSTRControl)([controller, dt, horizon]) | Temperature control of an exothermic continuous stirred-tank reactor. |
| [`BeerFermentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.BeerFermentation.html#easyiec.problems.BeerFermentation)([n_knots, horizon, dt, S0, ...]) | Design of a fermentation temperature profile. |
| [`FuzzyPartitionDesign`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.FuzzyPartitionDesign.html#easyiec.problems.FuzzyPartitionDesign)([n_terms]) | Interpretable fuzzy partitions of a variable (five linguistic terms on `[0,1]`). |
| [`PathPlanning`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PathPlanning.html#easyiec.problems.PathPlanning)([n_via, n_obstacles, seed, ...]) | A robot path through a field of circular obstacles. |
| [`ImageEnhancement`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageEnhancement.html#easyiec.problems.ImageEnhancement)([image, size]) | Photo colour grading with an eleven-parameter pipeline. |
| [`ImageSegmentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)([size, n_cells, seed, ...]) | Threshold-and-morphology segmentation of a synthetic microscopy scene with known ground truth. |
| [`JuliaSet`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.JuliaSet.html#easyiec.problems.JuliaSet)([max_iter]) | Filled Julia sets $z\mapsto z^2+c$ with smooth escape-time colouring. |
| [`StrangeAttractor`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.StrangeAttractor.html#easyiec.problems.StrangeAttractor)([n_points, n_iter]) | Clifford and Peter de Jong attractors rendered as log-density images. |
| [`IFSFractal`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.IFSFractal.html#easyiec.problems.IFSFractal)([n_points, n_iter]) | Iterated function systems (Hutchinson, 1981; Barnsley, 1988) drawn by the chaos game. |
| [`FractalFlame`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.FractalFlame.html#easyiec.problems.FractalFlame)([n_points, n_iter]) | Fractal flames (Draves and Reckase, 2008): nonlinear IFS with log-density colouring. |
| [`CPPNArt`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CPPNArt.html#easyiec.problems.CPPNArt)() | Images from compositional pattern-producing networks (Stanley, 2007), as in Picbreeder. |
| [`Harmonograph`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Harmonograph.html#easyiec.problems.Harmonograph)([n_points]) | Harmonograph drawings: two damped pendulums per axis. |
| [`Biomorph`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Biomorph.html#easyiec.problems.Biomorph)() | Dawkins's biomorphs (*The Blind Watchmaker*, 1986). |
| [`LSystemPlant`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.LSystemPlant.html#easyiec.problems.LSystemPlant)([max_chars]) | Bracketed L-system plants (Prusinkiewicz and Lindenmayer, 1990, Fig. |
| [`CellularAutomaton`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CellularAutomaton.html#easyiec.problems.CellularAutomaton)([width, steps]) | One-dimensional, three-state totalistic cellular automata (Wolfram, 1984) as space–time images. |
| [`SuperShape`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SuperShape.html#easyiec.problems.SuperShape)() | Nested superformula shapes (Gielis, 2003). |
| [`ColorPalette`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ColorPalette.html#easyiec.problems.ColorPalette)() | Five-colour palettes previewed on a dashboard card. |
| [`ChartStyle`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChartStyle.html#easyiec.problems.ChartStyle)() | Styles of a small line/bar chart (colours, widths, grid, fonts, chart type). |
| [`ChernoffFace`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChernoffFace.html#easyiec.problems.ChernoffFace)() | Chernoff faces (Chernoff, 1973): facial features as design variables. |
| [`GraphLayout`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.GraphLayout.html#easyiec.problems.GraphLayout)([graph]) | Aesthetic drawing of a network (Zachary's karate club, Zachary 1977, via networkx). |
| [`Melody`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Melody.html#easyiec.problems.Melody)([n_steps]) | Sixteen-step melodies in a chosen scale. |
| [`TextDesign`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.TextDesign.html#easyiec.problems.TextDesign)([topic, keywords, client, ...]) | Short texts (slogans, taglines) for a given topic. |
| [`TemplateText`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.TemplateText.html#easyiec.problems.TemplateText)([templates, bank]) | Offline representation of short texts (template generation, lexical operators). |
| [`LLMText`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.LLMText.html#easyiec.problems.LLMText)(client, topic[, language, style, ...]) | LLM-based generation, mutation and crossover of texts (with an offline fallback). |

## Functions

| [`make`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.make.html#easyiec.problems.make)(name, **kw) | Instantiate a problem by registry name: `make("julia")`. |
|---|---|
| [`list_problems`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.list_problems.html#easyiec.problems.list_problems)() | Overview table (pandas) of the problem library. |
| [`response_metrics`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.response_metrics.html#easyiec.problems.response_metrics)(t, y, r, u, t0[, t1, band]) | IAE, overshoot (%), settling time and input total variation of a setpoint response on `[t0,t1)`. |
| [`contrast_ratio`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.contrast_ratio.html#easyiec.problems.contrast_ratio)(a, b) | WCAG 2.1 contrast ratio $(L_1+0.05)/(L_2+0.05)$ (1 to 21). |
| [`relative_luminance`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.relative_luminance.html#easyiec.problems.relative_luminance)(rgb) | WCAG 2.1 relative luminance of an sRGB colour in `[0,1]`. |
| [`synthetic_cells`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.synthetic_cells.html#easyiec.problems.synthetic_cells)([size, n, seed, noise, ...]) | A microscopy-like scene with its true mask. |
| [`synthetic_photo`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.synthetic_photo.html#easyiec.problems.synthetic_photo)([size, seed]) | A procedurally generated landscape (sky, sun, hills, lake, trees) in `[0,1]`. |

## Constants

| [`PROBLEMS`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PROBLEMS.html#easyiec.problems.PROBLEMS) |  |
|---|---|
