> Every example builds its own problem, runs an interactive evolutionary process with a simulated, metric or AI evaluator, explains what happens and ends with a picture of the process.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/index.html

# Example gallery

Every example builds its own problem, runs an interactive evolutionary process with a simulated, metric or AI evaluator, explains what happens and ends with a picture of the process. The examples run without a network connection: the AI judges are replaced by the offline `MockJudgeClient`, and the last section shows the same code with Claude. Replace the evaluator by `easyiec.ui.JupyterGallery` and you become the evaluator yourself. The same scripts produce the figures of the book.

## First steps: sessions, protocols, spaces and logs

!

[A first interactive session: evolving a Julia set](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_01_first_session.html)

A first interactive session: evolving a Julia set

!

[Seven ways to answer: feedback protocols](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_02_protocols.html)

Seven ways to answer: feedback protocols

!

[Search spaces and the problem zoo](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_03_problem_zoo.html)

Search spaces and the problem zoo

!

[Everything is logged: genealogy, lineage and the map of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_04_session_log.html)

Everything is logged: genealogy, lineage and the map of a session

!

[From the MATLAB toolbox: the popu workflow](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_05_matlab_workflow.html)

From the MATLAB toolbox: the popu workflow

## Interactive algorithms

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[Preferential Bayesian optimization, line search and gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html)

Preferential Bayesian optimization, line search and gallery

!

[Interactive MAP-Elites: a diverse archive instead of one winner](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_04_map_elites.html)

Interactive MAP-Elites: a diverse archive instead of one winner

!

[Many objectives, one person: reference-point NSGA-II](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_05_nsga2_reference.html)

Many objectives, one person: reference-point NSGA-II

!

[Fighting fatigue with a surrogate of the evaluator](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_06_surrogate.html)

Fighting fatigue with a surrogate of the evaluator

!

[The Blind Watchmaker and novelty-filtered galleries](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_07_watchmaker_novelty.html)

The Blind Watchmaker and novelty-filtered galleries

## Evaluators: simulated users, AI judges, panels and people

!

[Simulated users: benchmarking with a known ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_01_simulated_users.html)

Simulated users: benchmarking with a known ground truth

!

[An AI judge in the loop: prompts, images and debiasing](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_02_llm_judge.html)

An AI judge in the loop: prompts, images and debiasing

!

[Panels: several evaluators, one decision](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_03_panels.html)

Panels: several evaluators, one decision

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases

!

[Verbal steering: “much brighter, slightly less saturated”](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_05_verbal_steering.html)

Verbal steering: "much brighter, slightly less saturated"

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons

## Validation and benchmarking

!

[Auditing a judge before trusting it](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_01_judge_audit.html)

Auditing a judge before trusting it

!

[Psychometric audit: how small a difference can the judge see?](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_02_psychometric.html)

Psychometric audit: how small a difference can the judge see?

!

[May the AI replace the annotators? The alt-test and prediction-powered inference](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_03_alt_test_ppi.html)

May the AI replace the annotators? The alt-test and prediction-powered inference

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users

!

[A judge-substitution study](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html)

A judge-substitution study

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

## Engineering applications

!

[PID tuning by looking at step responses](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_01_pid_tuning.html)

PID tuning by looking at step responses

!

[Controlling an exothermic reactor at its unstable steady state](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_02_cstr_control.html)

Controlling an exothermic reactor at its unstable steady state

!

[Designing a beer fermentation temperature profile](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_03_beer_fermentation.html)

Designing a beer fermentation temperature profile

!

[Fuzzy partitions and robot paths: geometry an expert can judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_04_fuzzy_and_paths.html)

Fuzzy partitions and robot paths: geometry an expert can judge

!

[Tuning an image-segmentation pipeline with a ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_05_segmentation.html)

Tuning an image-segmentation pipeline with a ground truth

## Visual, creative and design applications

!

[Fractals: Julia sets, strange attractors, IFS and flames](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_01_fractals.html)

Fractals: Julia sets, strange attractors, IFS and flames

!

[Generative art: CPPNs, harmonographs, superformula and cellular automata](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_02_generative_art.html)

Generative art: CPPNs, harmonographs, superformula and cellular automata

!

[Artificial life: biomorphs and L-system plants](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_03_artificial_life.html)

Artificial life: biomorphs and L-system plants

!

[Design: palettes, chart styles, faces and network drawings](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_04_design.html)

Design: palettes, chart styles, faces and network drawings

!

[Photo enhancement: grading an image by eye](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_05_photo_enhancement.html)

Photo enhancement: grading an image by eye

!

[Beyond images: melodies and slogans](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_06_music_and_text.html)

Beyond images: melodies and slogans

## Working with Claude (needs an API key, not executed in the gallery)

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session

!

[Validating Claude as a judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_02_validation_study.html)

Validating Claude as a judge

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
