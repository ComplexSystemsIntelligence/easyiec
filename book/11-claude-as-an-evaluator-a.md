# 11 Claude as an evaluator: a validation study

> The previous chapters used mock AI judges whose errors are known. This chapter applies the validation protocol of section 6.8 to real vision–language models, two Claude models, on three problems with an objective ground truth…

Source: https://complexsystemsintelligence.github.io/easyiec/book/11-claude-as-an-evaluator-a.html

## Chapter 11
Claude as an evaluator: a validation study

The previous chapters used mock AI judges whose errors are known. This chapter applies the validation protocol of section [6.8](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#a-protocol-for-introducing-an-ai-judge) to real vision–language models, two Claude models, on three problems with an objective ground truth: what the models can see (psychometric audits), whether they are consistent (swap test and transitivity), how they compare with simulated people on the same queries, how well they steer a closed-loop session, and how much a calibrated hybrid asks of a person. The study is reproducible with one script.

### 11.1 Design

The study (tools/claude_validation.py) has five parts. Every request goes through a cached client, so a rerun repeats the results exactly and costs nothing; every judge uses the prompts of section [5.3](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#ai-judges) with images of 224×224 pixels in a labelled grid, and, unless stated otherwise, asks each query in both presentation orders. The models are Claude Haiku 5.5 and Claude Sonnet 5.5, called through the Anthropic Messages API with low reasoning effort and structured JSON output. Simulated observers serve as references wherever a person would.

V1: psychometric audits. Three attributes with an objective measure: the brightness of Julia-set images (“choose the brighter image”), the happiness of Chernoff faces (the mouth curvature, “choose the face that looks happier”) and the quality of segmentations (the Dice coefficient against the true mask, “choose the segmentation whose red outlines match the bright cells more accurately”). Duels are drawn at five levels of difference, concentrated at small differences, and a Weibull function with a lapse rate is fitted (eq. ([6.2](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#x8-56002r2))). A simulated observer with noise 0.02 on the attribute serves as reference.

V2: swap test and transitivity. Random pairs of Julia sets are judged for beauty in both orders without debiasing, and a seven-image round robin counts cyclic triads (section [6.2](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#diagnostics-of-a-judge)).

V3: judge substitution. The same duels of segmentations and of PID step responses are answered by both models, by a careful and a noisy simulated person, and by the noise-free oracle of each problem (the Dice-based and the control utility), giving accuracies and AUROCs of the reported uncertainty (section [6.7](https://complexsystemsintelligence.github.io/easyiec/book/06-validating-evaluators.html#the-judgesubstitution-study)). Because most random PID genomes give an unusable controller, the duels are also split by the oracle utility difference into clear duels (|Δu|≥0.05) and near ties, and the PID comparison is repeated on plausible controllers, drawn at random among those with utility above 0.05.

V4: closed loop. An interactive GA tunes the segmentation pipeline for eight generations, with each model as the evaluator, compared with a simulated user and with random search; the Dice-based utility of every shown pipeline is recorded.

V5: calibrated hybrid. For each model, a calibration session of eight DE queries (64 duels) in which both the model and a careful simulated person answer provides labels; a risk-controlled hybrid (𝜀=0.3, δ=0.1, audit rate 0.15, one label per duel) then lets the model answer ten further queries and escalates to the person whenever the bound requires it (section [5.6](https://complexsystemsintelligence.github.io/easyiec/book/05-evaluators.html#hybrid-evaluation-with-risk-control)).

### 11.2 Results

The study used claude-haiku-5-5, claude-sonnet-5-5 and made 440 API calls at an estimated cost of US$ 1.11 (list prices; scale 1.0).

Table 11.1. V1: psychometric audits. Accuracy over all duels, 75 % threshold of the fitted Weibull function in units of the attribute (brightness and happiness features in[0,1], Dice coefficient) and lapse rate.

| evaluator | attribute | accuracy | threshold | lapse | duels |
|---|---|---|---|---|---|
| claude-haiku-5-5 | brightness | 0.68 | 0.034 | 0.01 | [8, 8, 8, 8, 8] |
| claude-haiku-5-5 | happiness | 0.69 | 0.099 | 0.01 | [8, 8, 8, 8, 8] |
| claude-haiku-5-5 | segmentation | 0.57 | 0.029 | 0.08 | [8, 8, 8, 8, 8] |
| claude-sonnet-5-5 | brightness | 0.69 | 0.025 | 0.01 | [8, 8, 8, 8, 8] |
| claude-sonnet-5-5 | happiness | 0.75 | 0.128 | 0.01 | [8, 8, 8, 8, 8] |
| claude-sonnet-5-5 | segmentation | 0.59 | 0.224 | 0.01 | [8, 8, 8, 8, 8] |
| simulated (noise 0.02) | brightness | 0.60 | 0.019 | 0.01 | [8, 8, 8, 8, 8] |
| simulated (noise 0.02) | happiness | 0.88 | 0.006 | 0.00 | [8, 8, 8, 8, 8] |
| simulated (noise 0.02) | segmentation | 0.72 | 0.008 | 0.03 | [8, 8, 8, 8, 8] |

![Figure 11.1](https://complexsystemsintelligence.github.io/easyiec/book/figures/claude/v1_psychometric.png)

Figure 11.1. V1: proportion of correct duels against the attribute difference and fitted Weibull functions for brightness (Julia sets), happiness (Chernoff faces) and segmentation quality (Dice coefficient), Claude models and a simulated reference observer.

Table 11.2. V2: swap test on random pairs of Julia sets (“more beautiful”), without debiasing, and a seven-image round robin.

| model | consistency | first wins | ties | cyclic triads | ζ |
|---|---|---|---|---|---|
| claude-haiku-5-5 | 1.00 | 0.50 | 0.00 | 0 | 1.00 |
| claude-sonnet-5-5 | 1.00 | 0.50 | 0.00 | 0 | 1.00 |

Table 11.3. V3: the same duels answered by Claude and by simulated people; agreement with the noise-free oracle and AUROC of the reported uncertainty for predicting errors.

| problem | evaluator | oracle accuracy | AUROC |
|---|---|---|---|
| segmentation | claude-haiku-5-5 | 0.63 | 0.83 |
| segmentation | claude-sonnet-5-5 | 0.72 | 0.64 |
| segmentation | simulated careful (0.02) | 0.73 | — |
| segmentation | simulated noisy (0.15) | 0.73 | — |
| pid | claude-haiku-5-5 | 0.82 | 0.92 |
| pid | claude-sonnet-5-5 | 0.88 | 1.00 |
| pid | simulated careful (0.02) | 0.53 | — |
| pid | simulated noisy (0.15) | 0.60 | — |

Table 11.4. V3 split by the oracle utility difference|Δu|: accuracy on all duels, on clear duels (|Δu|≥0.05) and on near ties (|Δu|<0.05), each with the share of duels answered with a tie (an explicit tie or different winners in the two presentation orders). “PID, plausible” repeats the PID comparison on controllers with utility above 0.05.

|  |  |  | clear | near tie |
|---|---|---|---|---|
|  |  |  |
| problem | evaluator | all | accuracy | ties | accuracy | ties |
| segmentation | claude-haiku-5-5 | 0.63 | 0.65 | 0.24 | 0.62 | 0.15 |
| segmentation | claude-sonnet-5-5 | 0.72 | 0.85 | 0.06 | 0.54 | 0.15 |
| segmentation | simulated careful (0.02) | 0.73 | 1.00 | 0.00 | 0.38 | 0.00 |
| segmentation | simulated noisy (0.15) | 0.73 | 0.76 | 0.00 | 0.69 | 0.00 |

segmentation: 17 clear and 13 near-tie duels of 30

|  |
| PID, random | claude-haiku-5-5 | 0.82 | 1.00 | 0.00 | 0.79 | 0.19 |
| PID, random | claude-sonnet-5-5 | 0.88 | 1.00 | 0.00 | 0.87 | 0.12 |
| PID, random | simulated careful (0.02) | 0.53 | 1.00 | 0.00 | 0.46 | 0.00 |
| PID, random | simulated noisy (0.15) | 0.60 | 0.75 | 0.00 | 0.58 | 0.00 |

PID, random: 4 clear and 26 near-tie duels of 30

|  |
| PID, plausible | claude-haiku-5-5 | 0.68 | 0.73 | 0.27 | 0.56 | 0.62 |
| PID, plausible | claude-sonnet-5-5 | 0.78 | 0.91 | 0.09 | 0.44 | 0.38 |
| PID, plausible | simulated careful (0.02) | 0.97 | 1.00 | 0.00 | 0.88 | 0.00 |
| PID, plausible | simulated noisy (0.15) | 0.70 | 0.86 | 0.00 | 0.25 | 0.00 |

PID, plausible: 22 clear and 8 near-tie duels of 30

|  |

![Figure 11.2](https://complexsystemsintelligence.github.io/easyiec/book/figures/claude/v4_closed_loop.png)

Figure 11.2. V4: best ground-truth (Dice-based) utility of segmentation tuning with an interactive GA when Claude, a simulated user or random search decides.

Table 11.5. V4: final best utility of the closed-loop sessions.

| evaluator | best utility | runs |
|---|---|---|
| claude-haiku-5-5 | 0.510 | 2 |
| claude-sonnet-5-5 | 0.754 | 2 |
| simulated user (0.05) | 0.748 | 2 |
| random search | 0.602 | 2 |

Table 11.6. V5: calibration labels (queries answered by both the model and the simulated person) with their mean disagreement per duel, then a risk-controlled session (tolerance𝜀=0.3,δ=0.1, audit rate 0.15, eight duels per query): queries, escalations, human share, final admissible threshold and best ground-truth utility.

| AI | labels | disagreement | queries | to person | share | τ | best |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 8 | 0.35 | 10 | 10 | 1.00 | none | 0.878 |
| claude-sonnet-5-5 | 8 | 0.31 | 10 | 10 | 1.00 | none | 0.878 |

### 11.3 What the measurements show

Perception. On brightness both models resolve differences close to those of the simulated reference observer: the 75 % thresholds are 0.034 (Haiku) and 0.025 (Sonnet) against 0.019, in units of the mean-brightness feature (table [11.1]). Facial expression is harder; the models need a difference in mouth curvature sixteen and twenty-one times larger than the reference (0.10 and 0.13 against 0.006). Segmentation quality is the hardest. Sonnet’s psychometric function is shallow (threshold 0.22 in Dice units, slope 0.55), and Haiku’s fit is steep but capped by a lapse rate of 0.08: even at the largest difference, half a Dice unit, Haiku chose correctly in only three duels out of four, so its fitted threshold of 0.029 does not mean fine discrimination. At the smallest differences (0.001 Dice) both models fell below chance (0.19 and 0.31), which points to a criterion that differs from the Dice coefficient rather than to mere noise; the rationales of V4 point the same way, although eight duels cannot establish the effect on their own. With eight duels per level the standard error of a proportion near 0.75 is about 0.15, so the thresholds are estimates of order of magnitude: they separate brightness from expression and segmentation, but they do not rank the two models on a single attribute.

Consistency. Neither model changed its verdict when the order of two fractals was swapped (fifteen pairs each), and the seven-image round robin contained no cyclic triad (ζ=1, table [11.2]). With fifteen pairs, the rule of three bounds the rate of order-dependent verdicts at about 0.2 with 95 % confidence. On random fractals, whose differences are large, no position effect appeared; on harder material it did. In V3 Haiku answered with a tie — an explicit tie or different winners in the two orders — on 24 % of the clear segmentation duels and 27 % of the clear duels between plausible controllers, Sonnet on 6 % and 9 % (table [11.4]). Asking each query in both orders is therefore cheap insurance rather than a formality.

Substitution. The raw accuracies of table [11.3] mislead on PID. About 70 % of random PID genomes yield an unusable controller with a utility of practically zero, so 26 of the 30 duels are near ties. The simulated people, whose noise is added on the utility scale, cannot resolve them and answer at chance, whereas the models evidently tell an unusable step response from a slightly less unusable one, a difference the utility keeps only in the immediate vicinity of zero, and agree with the oracle on 79 % and 87 % of these duels. This says more about the limits of additive noise as a model of people than about the models. On clear duels the picture is consistent across problems: Sonnet is right on 85 % (segmentation) and 91 % (plausible controllers) of them, between the careful simulated person (100 %) and the noisy one (76 % and 86 %); Haiku reaches 65 % and 73 %, below the noisy person, largely because of its ties. The reported uncertainty, the disagreement between the two views, flags the errors: its AUROC on the original duels is 0.83 (segmentation) and 0.92 (PID) for Haiku, 0.64 and 1.00 for Sonnet.

Closed loop. With Sonnet as the evaluator, the interactive GA reached the same segmentation quality as with the simulated user: best utilities of 0.899 and 0.608 against 0.890 and 0.606 in the two seeds, both above random search (0.639 and 0.565), with a Dice coefficient of 0.88 and one miscounted cell in the better run (fig. [11.2]). With Haiku the session went nowhere: in one seed the best pipeline never improved on the initial population, in the other it ended at 0.382, below random search. Haiku’s rationales show why. It consistently preferred tight outlines without spurious regions, “though they miss several dimmer cells”, and its best pipelines were ten and nine cells off the true count (Dice 0.41 and 0.40). The goal named both requirements; the model weighed them differently from the Dice coefficient, and the GA faithfully optimized the model’s reading. A session of 72 images cost about US$ 0.003 with Haiku and US$ 0.07 with Sonnet.

Hybrid. In the calibration sessions the model and the simulated person disagreed on 35 % (Haiku) and 31 % (Sonnet) of the 64 duels. With a tolerance of 0.3 neither model qualified to answer alone, and the risk policy sent all ten queries of each session to the person (table [11.6]). The first run of the study exposed a boundary case of the implementation: when no threshold was admissible, the policy set τ=0, which still let through the queries on which the two views agreed completely, two of ten for Haiku. The package now escalates every query in this case, and the table reports the corrected run. The outcome is also a matter of sample size. The Hoeffding margin of 64 duels is ln⁡10∕128≈0.13, so at 𝜀=0.3 even a flawless model would be admitted only if its disagreement with the person stayed below 0.17, while late in a search many duels are near ties on which two careful people disagree as well. A calibration set of n duels can admit a model with mean disagreement d¯ at tolerance 𝜀 only if

| n≥ln⁡(1∕δ)2(𝜀−d¯)2; | (11.1) |
|---|---|

for Sonnet’s 0.31 and 𝜀=0.4 this is about 150 duels, nineteen queries of eight duels. The tolerance should therefore be set against the disagreement between two answers of the same person (a test–retest measurement), and the calibration session sized with eq. ([11.1]) before the hybrid is expected to save effort.

Cost and practical reading. The whole study, including the supplementary analyses of clear duels, plausible controllers and the corrected hybrid, made 440 API calls and cost US$ 1.11 at list prices, 94 % of it for Sonnet. Three practical conclusions follow. Sonnet 5.5 can stand in for a moderately careful evaluator on visual technical criteria when the candidates differ clearly, and it steers a closed-loop session as well as a simulated user; Haiku 5.5 is cheap, but on segmentation it is not reliable. Fine distinctions of the kind a late gallery presents are beyond both models, whose thresholds for expression and segmentation quality are an order of magnitude above those of a careful observer; this is exactly the region in which a hybrid should hand the decision to the person. Finally, the measurement against a ground truth exposed a difference in reading the goal (precision of the outlines over coverage of the cells) that no consistency check would have revealed.

### 11.4 What the study can and cannot show

The attributes of V1 were chosen because they have an objective measure, not because they are what people care about most; a model that sees brightness and segmentation quality well may still judge beauty differently from a given person, and only a comparison with that person can tell (step 3 of the protocol). The simulated people of V3–V5 stand in for real ones, so the study measures the models against the ground truth and against hypotheses about people, not against people. The models, their prices and their behaviour change between versions; the cached responses document the version that was measured, and the script makes the measurement repeatable for the next one. The samples are small: eight duels per level in V1, thirty duels per problem in V3 and two seeds in V4, so differences of a few percentage points between the models are within sampling error, and the conclusions above rest only on differences that are large compared with it. Finally, the study is small by the standards of LLM evaluation, but in IEC a session consists of a few dozen queries, and the questions it answers — can the model see the differences between the candidates of a late gallery, is it consistent, does its uncertainty flag its errors — are the ones that decide whether it can take part in such a session.

In a nutshell: Claude as an evaluator

- Five measurements — psychometric audits, swap test and transitivity, judge substitution, closed-loop tuning and a calibrated hybrid — characterize a vision–language judge for IEC on problems with an objective ground truth.
- Sonnet 5.5 is right on 85–91 % of clearly different technical duels, between a careful and a noisy simulated person, and steers an interactive GA as well as a simulated user; Haiku 5.5 reads the segmentation goal differently from the Dice coefficient and fails in the closed loop.
- Both models are consistent under order swaps on easy material, but their thresholds for facial expression and segmentation quality are an order of magnitude above a careful observer’s; the disagreement between presentation orders predicts their errors.
- A risk-controlled hybrid needs a calibration set sized by the Hoeffding bound (eq. ([11.1])); with 64 duels neither model qualified at tolerance 0.3.
- One cached script reproduces the study, which cost about one US dollar.
