# C The example gallery

> Every method of the toolbox has at least one runnable example script. The scripts build their own problems and evaluators, run without a network connection (AI judges are replaced by the offline mock model), and explain the…

Source: https://complexsystemsintelligence.github.io/easyiec/book/c-the-example-gallery.html

## Appendix C
The example gallery

Every method of the toolbox has at least one runnable example script. The scripts build their own problems and evaluators, run without a network connection (AI judges are replaced by the offline mock model), and explain the method in their comments. The same scripts produce the gallery of the online documentation, the Jupyter notebooks, and every computed figure and code listing of this book; the scripts of the last folder call Claude and need an API key. The tables below list them by folder of examples/, with the first figure of the book that each script produced.

### C.1 First steps: sessions, protocols, spaces and logs

Folder examples/01_basics/. The methods are described in chapter [2](https://complexsystemsintelligence.github.io/easyiec/book/02-foundations.html#foundations).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_first_session.py | A first interactive session: evolving a Julia set | [1.2](https://complexsystemsintelligence.github.io/easyiec/book/01-introduction.html#four-galleries-of-an-interactive-ga-on-julia-sets) |
|  |  |  |
| plot_02_protocols.py | Seven ways to answer: feedback protocols | [2.1](https://complexsystemsintelligence.github.io/easyiec/book/02-foundations.html#information-effort-and-implied-pairs-per-protocol) |
|  |  |  |
| plot_03_problem_zoo.py | Search spaces and the problem zoo | [2.2](https://complexsystemsintelligence.github.io/easyiec/book/02-foundations.html#the-problem-zoo) |
|  |  |  |
| plot_04_session_log.py | Everything is logged: genealogy, lineage and the map of a session | [7.1](https://complexsystemsintelligence.github.io/easyiec/book/07-visualizing-interactive-search.html#the-genealogy-of-an-easyiec-session) |
|  |  |  |
| plot_05_matlab_workflow.py | From the MATLAB toolbox: the popu workflow | — |
|  |  |  |
|  |

### C.2 Interactive algorithms

Folder examples/02_algorithms/. The methods are described in chapter [3](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#interactive-algorithms).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_easyiec_es.py | The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks | [3.2](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#easyiec-es-and-ga-on-an-ellipsoid-landscape) |
|  |  |  |
| plot_02_cmaes_pso_de.py | CMA-ES, interactive PSO and pairwise differential evolution | [3.3](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#inside-cmaes-and-the-interactive-pso) |
|  |  |  |
| plot_03_bayesian.py | Preferential Bayesian optimization, line search and gallery | [4.2](https://complexsystemsintelligence.github.io/easyiec/book/04-learning-preferences.html#learned-utilities-of-pbo-line-search-and-gallery) |
|  |  |  |
| plot_04_map_elites.py | Interactive MAP-Elites: a diverse archive instead of one winner | [3.4](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#a-repertoire-of-julia-sets-from-interactive-mapelites) |
|  |  |  |
| plot_05_nsga2_reference.py | Many objectives, one person: reference-point NSGA-II | [3.5](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#referencepoint-nsgaii-for-pid-tuning) |
|  |  |  |
| plot_06_surrogate.py | Fighting fatigue with a surrogate of the evaluator | [4.3](https://complexsystemsintelligence.github.io/easyiec/book/04-learning-preferences.html#a-ga-with-and-without-a-surrogate) |
|  |  |  |
| plot_07_watchmaker_novelty.py | The Blind Watchmaker and novelty-filtered galleries | [3.1](https://complexsystemsintelligence.github.io/easyiec/book/03-interactive-algorithms.html#gallery-diversity-of-the-watchmaker-ga-and-noveltyiec) |
|  |  |  |
|  |

### C.3 Evaluators: simulated users, AI judges, panels and people

Folder examples/03_evaluators/. The methods are described in chapter [5](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#evaluators).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_simulated_users.py | Simulated users: benchmarking with a known ground truth | [5.1](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#choice-probabilities-of-the-simulated-user) |
|  |  |  |
| plot_02_llm_judge.py | An AI judge in the loop: prompts, images and debiasing | [5.2](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#what-order-reversal-does-for-a-positionbiased-judge) |
|  |  |  |
| plot_03_panels.py | Panels: several evaluators, one decision | [5.3](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#a-panel-against-a-single-member) |
|  |  |  |
| plot_04_escalation.py | Hybrid evaluation: the AI answers, people decide the hard cases | [5.5](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#three-escalation-policies-and-three-ai-judges) |
|  |  |  |
| plot_05_verbal_steering.py | Verbal steering: "much brighter, slightly less saturated" | [5.4](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#photo-enhancement-with-and-without-verbal-steering) |
|  |  |  |
| plot_06_preference_models.py | Learning a utility from comparisons | [4.1](https://complexsystemsintelligence.github.io/easyiec/book/04-learning-preferences.html#three-preference-models-fitted-to-the-same-comparisons) |
|  |  |  |
|  |

### C.4 Validation and benchmarking

Folder examples/04_validation/. The methods are described in chapter [6](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#validating-evaluators).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_judge_audit.py | Auditing a judge before trusting it | [6.1](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#an-audit-of-four-judges) |
|  |  |  |
| plot_02_psychometric.py | Psychometric audit: how small a difference can the judge see? | [6.3](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#psychometric-functions-of-three-judges) |
|  |  |  |
| plot_03_alt_test_ppi.py | May the AI replace the annotators? The alt-test and prediction-powered inference | — |
|  |  |  |
| plot_04_benchmark.py | A factorial benchmark with simulated users | [10.3](https://complexsystemsintelligence.github.io/easyiec/book/10-benchmarking-with-simulated-users.html#a-criticaldifference-diagram) |
|  |  |  |
| plot_05_compare_evaluators.py | A judge-substitution study | [6.5](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#a-judgesubstitution-study) |
|  |  |  |
| plot_06_reports.py | Reports, animations and the burden of a session | [7.4](https://complexsystemsintelligence.github.io/easyiec/book/07-visualizing-interactive-search.html#the-burden-of-four-protocols) |
|  |  |  |
|  |

### C.5 Engineering applications

Folder examples/05_engineering/. The methods are described in chapter [8](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#engineering-applications).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_pid_tuning.py | PID tuning by looking at step responses | [8.1](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#pid-tuning-sluggish-simc-and-iec) |
|  |  |  |
| plot_02_cstr_control.py | Controlling an exothermic reactor at its unstable steady state | [8.2](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#the-best-pid-and-dmc-tunings-of-the-reactor) |
|  |  |  |
| plot_03_beer_fermentation.py | Designing a beer fermentation temperature profile | [8.3](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#galleries-of-beer-fermentation-profiles) |
|  |  |  |
| plot_04_fuzzy_and_paths.py | Fuzzy partitions and robot paths: geometry an expert can judge | [8.4](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#galleries-of-fuzzy-partitions) |
|  |  |  |
| plot_05_segmentation.py | Tuning an image-segmentation pipeline with a ground truth | [8.5](https://complexsystemsintelligence.github.io/easyiec/book/08-engineering-applications.html#the-synthetic-segmentation-scene) |
|  |  |  |
|  |

### C.6 Visual, creative and design applications

Folder examples/06_visual/. The methods are described in chapter [9](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#visual-and-creative-applications).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_fractals.py | Fractals: Julia sets, strange attractors, IFS and flames | [9.1](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#random-fractals-of-four-families) |
|  |  |  |
| plot_02_generative_art.py | Generative art: CPPNs, harmonographs, superformula and cellular automata | [9.2](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#a-repertoire-of-cppn-images) |
|  |  |  |
| plot_03_artificial_life.py | Artificial life: biomorphs and L-system plants | [9.3](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#breeding-lsystem-plants-with-comments) |
|  |  |  |
| plot_04_design.py | Design: palettes, chart styles, faces and network drawings | [9.4](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#random-designs) |
|  |  |  |
| plot_05_photo_enhancement.py | Photo enhancement: grading an image by eye | [9.5](https://complexsystemsintelligence.github.io/easyiec/book/09-visual-and-creative-applications.html#photo-grading-with-the-sequential-gallery) |
|  |  |  |
| plot_06_music_and_text.py | Beyond images: melodies and slogans | — |
|  |  |  |
|  |

### C.7 Working with Claude (needs an API key)

Folder examples/07_claude/. The methods are described in chapter [11](https://complexsystemsintelligence.github.io/easyiec/book/11-claude-as-an-evaluator-a.html#claude-as-an-evaluator-a-validation-study).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| claude_01_judge_session.py | Claude as the evaluator of a session | — |
|  |  |  |
| claude_02_validation_study.py | Validating Claude as a judge | — |
|  |  |  |
| claude_03_hybrid_gallery.py | You and Claude together in a notebook gallery | — |
|  |  |  |
|  |
