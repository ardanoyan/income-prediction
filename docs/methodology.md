# Methodology

This page walks through the analysis in the order it was done, with the figure or number that drove each
decision. It is written for someone who wants to understand the project without opening the notebook.

Figures and numbers come from the team's reports, which were produced on the bank's real data at different
stages of the project. Where a figure or number is from an early run, the text says so. The notebook in this
repository, [`income-prediction.qmd`](../income-prediction.qmd), holds the code for sections 1 to 5, 7 and 8,
and its section numbers are given in brackets. The app of section 10 is in [`shiny/dss`](../shiny/dss/app.R).

- [1. Data and target](#1-data-and-target)
- [2. What the exploratory analysis showed](#2-what-the-exploratory-analysis-showed)
- [3. Removing redundancy among the predictors](#3-removing-redundancy-among-the-predictors)
- [4. Checking the linear model](#4-checking-the-linear-model)
- [5. Location through rent](#5-location-through-rent)
- [6. Interactions](#6-interactions)
- [7. Models and validation](#7-models-and-validation)
- [8. What drives the prediction](#8-what-drives-the-prediction)
- [9. Error analysis and consistency features](#9-error-analysis-and-consistency-features)
- [10. Delivery](#10-delivery)
- [11. Limits](#11-limits)

## 1. Data and target

The bank provided an extract of 11,714 applications collected in 2025. Each row combines three sources: the
e-Devlet income record, the credit bureau (KKB) report, and the fields the bank collects during registration
(age, education, occupation, employment status, province and district of residence).

**Target.** The target is verified monthly net income from e-Devlet. It is strongly right-skewed, so every
model predicts its logarithm. The team checked the choice with a Box-Cox test. [Notebook 4 and 5]

<p align="center">
  <img src="figures/income_log_distribution.png" alt="Histogram of verified income on a logarithmic scale" width="520">
</p>

**Which rows can be used.** Only applicants with a verified income can serve as labelled examples. Incomes
below 23,000 TL, a minimum-wage floor, are treated as reporting errors and excluded. The reports also remove
incomes above 200,000 TL, the e-Devlet reporting cap; the notebook here applies the lower bound. At the
December 2025 run this left 1,844 labelled applicants.

**Missing values.** The extract marks missing values with sentinel codes (`-999999`, `-999999999999.99`,
`19000101`). These are converted to proper missing values first. Four bureau history fields are missing for
about 13% of applicants. That absence is informative, because "no credit history" is not the same as "zero
risk", so it is kept as an indicator variable instead of being imputed away. [Notebook 2 and 3]

**Leakage.** Every column that carries the target or a decision taken after it is removed before modelling:
the e-Devlet income fields, the bank's own modelled income, the final income and the final limit. Declared
income is excluded as well; it comes back only in the transformed form described in section 9. In the
modelling recipe the e-Devlet fields are dropped explicitly, so verified income is only ever the response.
[Notebook 9]

## 2. What the exploratory analysis showed

**Declared income cannot be trusted as a number.** Declared income keeps rising while verified income
flattens near 30,000 TL. This gap between what applicants say and what the record shows is where the project
starts.

<p align="center">
  <img src="figures/declared_vs_verified_income.png" alt="Declared income against e-Devlet verified income with a LOESS smoother" width="430">
</p>

**Income follows a life cycle.** Mean income rises until the 40 to 44 age group and then falls toward
retirement age. A straight line in age cannot represent that, so age enters the linear model with a squared
term. [Notebook 5.2]

<p align="center">
  <img src="figures/income_by_age_group.png" alt="Mean income by age group, peaking at 40 to 44" width="560">
</p>

**The age slope depends on education.** The lines below are not parallel: income grows faster with age for
some education levels than for others. The final specification in the booklet report captures this with an
age by education interaction. In the notebook here the interaction was tested and then dropped, because it
inflated the variance of the other coefficients. [Notebook 7.1]

<p align="center">
  <img src="figures/age_income_by_education.png" alt="Age and income profiles by education level with non-parallel fitted lines" width="560">
</p>

**Bureau score and card utilisation have no simple relation with income.** Their smoothed curves against
income are nearly flat. They become useful only in combination with other variables, which is one reason the
project went beyond a single linear model. [Notebook 5.2]

## 3. Removing redundancy among the predictors

The bureau report describes the same thing many times over: total limit, maximum limit and average limit;
delinquency counts over 3, 6 and 12 months. A full OLS on everything is unstable, so it was used only as a
diagnostic. [Notebook 6.0]

The redundancy was handled in three steps.

1. **Pairwise screen.** All 1,326 pairs of numeric predictors were checked. For each highly correlated pair
   one of three actions was taken: drop the nested variable (maximum limit sits inside total limit), combine
   the two into a ratio that means something (instalments over limit as leverage, risk over limit as risk
   intensity, recent over yearly delinquency as acceleration), or keep both and let regularisation decide.
2. **LASSO selection.** LASSO was run on the full standardised design matrix with e-Devlet and post-decision
   fields excluded, at a penalty of 0.01. It kept 47 variables. When the penalty was tuned later over a grid
   of 50 values, cross-validation put the best value at 0.0127, close to the one used, and the simplest model
   within one standard error at 0.0268. [Notebook 6.0.2 and 10]
3. **VIF pruning.** The selected variables were refitted with ordinary least squares, and the worst
   variance-inflation terms were removed one at a time until every VIF was at most 10. [Notebook 6.0.3]

<p align="center">
  <img src="figures/lasso_tuning_curve.png" alt="Cross-validated RMSE against the LASSO penalty, with a minimum near 0.01" width="560">
</p>

The reduced model that came out of this explained about half of the variance in log income
(R² 0.497, adjusted 0.488, 34 terms, December 2025 run).

<p align="center">
  <img src="figures/reduced_ols_coefficients.png" alt="Coefficients of the reduced OLS model after LASSO selection and VIF pruning" width="620">
</p>

## 4. Checking the linear model

The linear model was tested against its own assumptions before any black-box model was trusted over it.
[Notebook 6.3 to 8.1]

- **Normality.** The Q-Q plot of residuals has heavy tails, mostly on the low-income side.
- **Constant variance.** The scale-location plot rises with the fitted value, and a non-constant variance test
  rejects homoscedasticity. Errors grow with income.
- **Influence.** A Bonferroni outlier test flagged two observations, and Cook's distance pointed to a small
  number of high-leverage cases.
- **Linearity.** Partial residual plots show where a straight line is wrong: age has an inverted U, and
  total card limit rises fast and then flattens.

<p align="center">
  <img src="figures/partial_residual_plots.png" alt="Partial residual plots for age, bureau score, card utilisation, total card limit and customer tenure" width="620">
</p>

These plots decided the transformations: a squared age term, logarithms of limits and payment amounts, a
square root of the bureau score, and z-scores so that the penalty treats all predictors on one scale.
[Notebook 6.4 to 6.6] The reports also describe a Box-Cox analysis run afterwards as a check, which did not
point to anything better than these simple forms.

## 5. Location through rent

Where someone lives says something about what they earn, and the bank knows the province of every applicant.
An average rent table for the 81 provinces, compiled from public sources (Endeksa, TÜİK, Emlak360), was
merged onto the customer table by province and log-transformed. [Notebook 5 and 11]

The panels below split applicants into income quartiles, 1 the lowest and 4 the highest. The tallest bar,
the most expensive province, grows steadily from the first quartile to the fourth.

<p align="center">
  <img src="figures/rent_by_income_quartile.png" alt="Distribution of provincial average rent in each income quartile" width="620">
</p>

Provincial rent stayed among the selected predictors in the linear models and appears in the importance
rankings of the tree models.

## 6. Interactions

Income drivers do not simply add up. Two tools were used to find the combinations that matter.

- **Trees for discovery.** Shallow regression trees show conditional splits in a readable way.
- **LASSO for screening.** All pairwise products of the standardised predictors, more than 2,500 of them,
  were put through LASSO. Almost all shrank to zero. The survivors were refitted with OLS, and aliased or
  high-VIF terms were removed.

The tree below was grown without the payment-capacity variables, to see what the rest of the data says on
its own. Total card limit splits first. Provincial rent then matters for applicants with lower limits, and
city for those with higher limits.

<p align="center">
  <img src="figures/interaction_tree.png" alt="Regression tree splitting on total card limit, then provincial rent and city" width="620">
</p>

This step is documented in the progress presentation and handout. Its code is not in the notebook here.

## 7. Models and validation

**Setup.** An 80/20 split stratified on log income, with stratified 10-fold cross-validation on the training
part. Categorical variables are dummy-encoded with rare levels pooled, and numeric predictors are standardised,
in a tidymodels recipe fitted on the training data. [Notebook 9]

**Models.** A null model that predicts the mean, as the floor every model has to beat. Then a decision tree,
random forest, k-nearest neighbours, LASSO, OLS, XGBoost and LightGBM. In the notebook the boosted models run
with 1,000 trees, depth 6 and a learning rate of 0.01, the random forest with 500 trees, and the LASSO penalty
is tuned over a grid.

**Cross-validated results on the log scale** (booklet report, Table 1):

| Model | R² | RMSE (log) | MAE (log) |
|---|---:|---:|---:|
| LightGBM | 0.4973 | 0.3118 | 0.2486 |
| XGBoost | 0.4760 | 0.3200 | 0.2610 |
| Random forest | 0.4515 | 0.3335 | 0.2748 |
| LASSO regression | 0.4241 | 0.3336 | 0.2757 |
| OLS regression | 0.3977 | 0.3421 | 0.2786 |
| Decision tree | 0.3694 | 0.3642 | 0.2882 |
| k-NN | 0.1601 | 0.4201 | 0.3268 |

R² is the squared correlation between actual and out-of-fold predicted log income. LASSO and random forest are
almost tied, which says that after the feature engineering little is left for a forest to find that a linear
model cannot use.

**Test-set results in TL** (poster):

| | Bank's multiplier rule | LightGBM |
|---|---:|---:|
| MAPE | 171.2% | 33.6% |
| RMSE | 99,504 TL | 18,007 TL |
| MAE | 51,791 TL | 10,154 TL |
| R² | 0.08 | 0.64 |

The poster reports test-set MAPE for the other models as about 108% for OLS, 86% for LASSO, 47% for random
forest and 41% for XGBoost.

**Back to TL.** A prediction of log income, exponentiated, estimates the median and not the mean. The reports
describe a smearing correction for this step. The notebook here uses the plain exponential.

**Where the best model is off.** The plot below is from the December 2025 run. Points follow the diagonal in
the middle of the range. At the low end the model predicts more than the verified income, and at the high end
less. Section 9 explains why.

<p align="center">
  <img src="figures/lightgbm_actual_vs_predicted.png" alt="LightGBM predicted against actual log income on the test set, December 2025 run" width="560">
</p>

## 8. What drives the prediction

Importance was computed for every model and rescaled so that the top feature in each model is 1.
[Notebook 9.5, 9.6 and 10.4]

<p align="center">
  <img src="figures/feature_importance_across_models.png" alt="Heatmap of relative feature importance across five models" width="700">
</p>

- **Occupation** is at or near the top in four of the five models.
- **Credit card limits** (total and maximum) carry most of the bureau signal.
- **Declared income** ranks high in the tree ensembles, in the transformed form described in the next section.
- Bureau score, tenure with the bureau and utilisation follow.

In the first runs the single strongest predictor was the bank's own "affordable instalment" field. The
importance and interaction analyses were later repeated without that field and its transforms, and the
heatmap above is from that later stage. The booklet report shows the earlier version of this figure.

## 9. Error analysis and consistency features

Once the average metrics stopped improving, the team looked at the largest individual errors. They were not
scattered at random.

<p align="center">
  <img src="figures/inconsistency_diagnostics.png" alt="Largest prediction errors by total credit card limit and verified income, bubble size showing the gap between declared and verified income" width="700">
</p>

Two patterns stand out.

- **Limit inflation.** Very high card limits with low verified income (red), far above what the formal
  salary would explain.
- **Hidden wealth.** High income with a low card limit (blue).

Bubble size is the gap between declared and verified income, and the largest bubbles sit in these regions.
These are real applicants, and removing them would have made the test results look better than the model
would perform in use. They were kept, and the inconsistency itself was turned into features:

| Feature | Definition | What it captures |
|---|---|---|
| `log_beyan` | log of declared income | Declared income as a signal of credibility, not as the answer |
| `limit_income_leverage` | log of total card limit over declared income | Over-leveraged low-income and under-reported high-capacity profiles |
| `utilization_risk` | card utilisation times card limit | High limit combined with aggressive use |
| `anomaly_score` | Isolation Forest score over income, limit, age and utilisation | Unusual profiles, down-weighted without being removed |
| interactions | risk flag by limit, anomaly score by limit | Lets the meaning of a card limit depend on risk |

This step is documented in the progress presentation and handout. Its code is not in the notebook here.

## 10. Delivery

**Decision-support app.** The model was delivered as an R Shiny application with four pages: single
prediction from a form, batch prediction from a CSV or Excel upload with export, model information, and a
user guide. The analyst can choose OLS, LASSO or LightGBM and compare them. The code is in
[`shiny/dss/app.R`](../shiny/dss/app.R).

<p align="center">
  <img src="figures/dss_model_info_demo.png" alt="Model information page of the decision-support app" width="560">
</p>

The screenshot shows the app in demo mode, which is how it starts in this repository because the fitted
models are not published. The metrics on screen are placeholders.

**Where it sits.** The bank runs credit decisions through a rule-based decisioning platform. The model is
designed as an income estimation layer in front of it: it reads fields the bank already stores and returns a
predicted monthly net income for the existing limit calculation. Its output is a signal for the credit
analyst, who keeps the final decision.

**Rollout.** The plan was a shadow period in which the model scores incoming applications without affecting
decisions, while e-Devlet verification continues and provides the ground truth for comparison.

**Portfolio run.** In April 2026 one batch run scored 19,963 customers in under a minute. Median predicted
income was 55,638 TL, and the predictions of the three models were almost perfectly correlated (poster).

## 11. Limits

- **The target is imperfect.** Verified income is formal salary only. A model trained on it learns to
  predict formal salary, and total income is exactly what the bank cannot observe.
- **Few labelled rows.** Only applicants with a plausible verified income can be used for training.
- **The explainable model is less accurate than the benchmark.** On the cross-validated log scale LASSO is
  close to LightGBM (RMSE 0.334 against 0.312). On the test set in TL the poster reports a much wider gap.
- **Errors grow with income.** The variance is not constant, and the highest incomes are under-predicted.
- **The documents do not all quote the same figures.** They were written at different stages. For the new
  model's MAPE the poster gives 33.6%, the booklet abstract 27.6% and a LightGBM plot in the presentation 23%.
- **No out-of-time test in this repository.** The split is random within one extract.

## Sources

- [Booklet report](reports/HYFGT_booklet_report.pdf): data preparation, final specification, Table 1,
  verification and validation, integration.
- [Progress presentation](reports/HYFGT_second_progress_presentation.pdf) and
  [handout](reports/HYFGT_second_progress_handout.pdf): transformations, interactions, rent, error analysis,
  consistency features.
- [Poster](HYFGT_poster.pdf): test-set metrics, model comparison in MAPE, portfolio run.
- The team's first progress report (December 2025, an interim report that is not included here) for the
  December figures.
