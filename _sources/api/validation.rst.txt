Evaluation and validation
=========================

.. currentmodule:: easyiec.validation

.. automodule:: easyiec.validation
   :no-members:

Agreement statistics, judge diagnostics, psychometric audits, alt-test, PPI, run measures, statistics and experiment drivers.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   PsychometricResult
   JudgeAudit
   AltTestResult
   BenchmarkResult
   EvaluatorComparison

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   kendall_tau
   spearman_rho
   rbo
   topk_overlap
   cohen_kappa
   fleiss_kappa
   krippendorff_alpha
   kendall_w
   icc
   feedback_agreement
   pairwise_agreement_matrix
   position_consistency
   position_bias
   self_consistency
   transitivity
   psychometric_audit
   calibration
   scale_usage
   audit_judge
   make_individuals
   alt_test
   benjamini_yekutieli
   ppi_mean
   labels_from_records
   curve_frame
   aggregate_curves
   evaluations_to_threshold
   area_under_curve
   burden
   diversity
   convergence_speed
   run_summary
   bootstrap_ci
   a12
   wilcoxon_paired
   mann_whitney
   holm
   friedman
   nemenyi_cd
   compare_groups
   run_benchmark
   compare_evaluators
   auroc
