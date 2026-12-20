> Photo colour grading with an eleven-parameter pipeline. Exposure, contrast, saturation, white balance (temperature and tint), gamma, highlights and shadows, vignette, sharpening and hue shift applied to a fixed photograph…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageEnhancement.html

# easyiec.problems.ImageEnhancement

classeasyiec.problems.ImageEnhancement(*image=None*, *size=256*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/image.html#ImageEnhancement)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Photo colour grading with an eleven-parameter pipeline.

Exposure, contrast, saturation, white balance (temperature and tint), gamma, highlights and shadows, vignette, sharpening and hue shift applied to a fixed photograph (scikit-image’s `coffee` sample when available, otherwise a synthetic landscape). The default hidden utility measures closeness to a reference grading (for benchmarks); real sessions state a goal (“warm, inviting, magazine-like”).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/image.html#ImageEnhancement.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.ImageEnhancement`

!

[Verbal steering: “much brighter, slightly less saturated”](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_05_verbal_steering.html)

Verbal steering: "much brighter, slightly less saturated"

!

[Photo enhancement: grading an image by eye](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_05_photo_enhancement.html)

Photo enhancement: grading an image by eye

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
