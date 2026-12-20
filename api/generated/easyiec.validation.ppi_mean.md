> Prediction-powered estimate and confidence interval of a population mean. hatθ=bar f_unlabeled-overline(f-y)_labeled with variance hatσ_f^2/N+hatσ_f-y^2/n (Angelopoulos et al., 2023).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.ppi_mean.html

# easyiec.validation.ppi_mean

easyiec.validation.ppi_mean(*y_labeled*, *yhat_labeled*, *yhat_unlabeled*, *alpha=0.05*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/inference.html#ppi_mean)

Prediction-powered estimate and confidence interval of a population mean.

$\hat\theta=\bar f_{\text{unlabeled}}-\overline{(f-y)}_{\text{labeled}}$ with variance $\hat\sigma_f^2/N+\hat\sigma_{f-y}^2/n$ (Angelopoulos et al., 2023). Also returns the classical estimate from the labeled data alone and the naive AI-only estimate for comparison.

## Examples using `easyiec.validation.ppi_mean`

!

[May the AI replace the annotators? The alt-test and prediction-powered inference](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_03_alt_test_ppi.html)

May the AI replace the annotators? The alt-test and prediction-powered inference
