> Threshold-and-morphology segmentation of a synthetic microscopy scene with known ground truth.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html

# easyiec.problems.ImageSegmentation

classeasyiec.problems.ImageSegmentation(*size=192*, *n_cells=20*, *seed=0*, *image=None*, *mask=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/image.html#ImageSegmentation)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Threshold-and-morphology segmentation of a synthetic microscopy scene with known ground truth.

Genes: Gaussian smoothing, background correction (subtraction of a large blur), relative threshold, opening and closing radii, minimum object area and polarity. The phenotype shows the found object outlines over the image; [`objectives()`] reports the Dice and Jaccard (IoU) coefficients against the hidden true mask and the error in the number of objects, so the visual judgments of people and vision models can be scored exactly.

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/image.html#ImageSegmentation.objectives)

Key performance indicators (engineering problems); empty by default.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/image.html#ImageSegmentation.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.ImageSegmentation`

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases

!

[A judge-substitution study](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html)

A judge-substitution study

!

[Tuning an image-segmentation pipeline with a ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_05_segmentation.html)

Tuning an image-segmentation pipeline with a ground truth

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session
