Preference learning
===================

.. currentmodule:: easyiec.preference

.. automodule:: easyiec.preference
   :no-members:

Bradley-Terry models, Gaussian-process preference learning and rank aggregation.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   PreferenceModel
   LinearBT
   KernelBT
   GPPreference

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   dataset_from_log
   pairs_to_arrays
   bt_scores
   copeland
   borda
   kemeny
   elo
   aggregate_rankings
   win_matrix
   cyclic_triads
