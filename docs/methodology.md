# Methodology

This page walks through the analysis in the order it was done, with the figure or number that drove each
decision. It is written for someone who wants to understand the project without opening the notebook.

Figures and numbers come from the team's reports, which were produced on the bank's real data at different
stages of the project. Where a figure or number is from the December 2025 run, the text says so. Each section
ends with a pointer to where the same step is treated at length:

- **Short report**: [HYFGT_booklet_report.pdf](reports/HYFGT_booklet_report.pdf), 14 pages, 10 April 2026,
  the final account.
- **Detailed report**: [HYFGT_first_progress_report.pdf](reports/HYFGT_first_progress_report.pdf), 158 pages,
  24 December 2025. Page numbers below are the ones printed on its pages.
- **Notebook**: [`income-prediction.qmd`](../income-prediction.qmd), which holds the code for sections 1 to 5,
  7 and 8. The app of section 10 is in [`shiny/dss`](../shiny/dss/app.R).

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
  <img width="100%" src="figures/income_log_distribution.png" alt="Histogram of verified income on a logarithmic scale">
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

*Read more: short report 2.2.4 (data preparation); detailed report 4.4.4, page 35.*

## 2. What the exploratory analysis showed

**Declared income cannot be trusted as a number.** Declared income keeps rising while verified income
flattens near 30,000 TL. This gap between what applicants say and what the record shows is where the project
starts.

<p align="center">
  <img width="100%" src="figures/declared_vs_verified_income.png" alt="Declared income against e-Devlet verified income with a LOESS smoother">
</p>

**Income follows a life cycle.** Mean income rises until the 40 to 44 age group and then falls toward
retirement age. A straight line in age cannot represent that, so age enters the linear model with a squared
term. [Notebook 5.2]

<p align="center">
  <img width="100%" src="figures/income_by_age_group.png" alt="Mean income by age group, peaking at 40 to 44">
</p>

**The age slope depends on education.** The lines below are not parallel: income grows faster with age for
some education levels than for others. The final specification in the short report captures this with an
age by education interaction. In the notebook here the interaction was tested and then dropped, because it
inflated the variance of the other coefficients. [Notebook 7.1]

<p align="center">
  <img width="100%" src="figures/age_income_by_education.png" alt="Age and income profiles by education level with non-parallel fitted lines">
</p>

**Bureau score and card utilisation have no simple relation with income.** Their smoothed curves against
income are nearly flat. They become useful only in combination with other variables, which is one reason the
project went beyond a single linear model. [Notebook 5.2]

*Read more: detailed report 2.2 (page 5) for declared against verified income, and 4.4.4 (pages 35 to 43) for
the exploratory analysis.*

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
  <img width="100%" src="figures/lasso_tuning_curve.png" alt="Cross-validated RMSE against the LASSO penalty, with a minimum near 0.01">
</p>

The reduced model that came out of this explained about half of the variance in log income
(R² 0.497, adjusted 0.488, 34 terms, December 2025 run; detailed report 4.5.7).

<p align="center">
  <img width="100%" src="figures/reduced_ols_coefficients.png" alt="Coefficients of the reduced OLS model after LASSO selection and VIF pruning">
</p>

*Read more: detailed report 4.4.5 (page 43) for the pairwise table and 4.4.6 (page 45) for LASSO selection and
tuning.*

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
  <img width="100%" src="figures/partial_residual_plots.png" alt="Partial residual plots for age, bureau score, card utilisation, total card limit and customer tenure">
</p>

These plots decided the transformations: a squared age term, logarithms of limits and payment amounts, a
square root of the bureau score, and z-scores so that the penalty treats all predictors on one scale.
[Notebook 6.4 to 6.6] A Box-Cox analysis run afterwards as a check did not point to anything better than
these simple forms. The team also tried automated alternatives, a Yeo-Johnson transform and a principal
component reduction of the bureau block, and kept the hand-built features.

*Read more: short report 3 (verification); detailed report 4.5.1 and 4.5.2, pages 63 to 70.*

## 5. Location through rent

Where someone lives says something about what they earn, and the bank knows the province of every applicant.
An average rent table for the 81 provinces, compiled from public sources (Endeksa, TÜİK, Emlak360), was
merged onto the customer table by province and log-transformed. [Notebook 5 and 11]

The boxes below split applicants into quartiles of verified income, 1 the lowest and 4 the highest. Median
provincial rent rises from about 17,000 TL in the lowest quartile to about 22,500 TL in the highest.

<p align="center">
  <img width="100%" src="figures/rent_by_income_quartile.png" alt="Boxplots of provincial average rent for each quartile of verified income">
</p>

On its own the link is weak: the correlation between provincial rent and verified income is 0.038. Rent earns
its place in combination with the other predictors. It survived LASSO selection, has the second largest
coefficient in the reduced OLS, and appears in the importance rankings of the tree models.

*Read more: detailed report 4.4.8, pages 59 to 62.*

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
  <img width="100%" src="figures/interaction_tree.png" alt="Regression tree splitting on total card limit, then provincial rent and city">
</p>

The code for this step is not in the notebook here.

*Read more: detailed report 4.5.3, pages 70 to 75.*

## 7. Models and validation

**Setup.** An 80/20 split stratified on log income, with stratified 10-fold cross-validation on the training
part. Categorical variables are dummy-encoded with rare levels pooled, and numeric predictors are standardised,
in a tidymodels recipe fitted on the training data. [Notebook 9]

**Models.** A null model that predicts the mean, as the floor every model has to beat. Then a decision tree,
random forest, k-nearest neighbours, LASSO, OLS, XGBoost and LightGBM. In the notebook the boosted models run
with 1,000 trees, depth 6 and a learning rate of 0.01, the random forest with 500 trees, and the LASSO penalty
is tuned over a grid.

**Cross-validated results on the log scale** (short report, Table 1):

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

**Test-set results in TL** (short report, Table 2):

| | Existing model | Proposed LASSO model |
|---|---:|---:|
| MAPE | 171.2% | 27.6% |
| RMSE | 99,504 TL | 10,089 TL |
| MAE | 51,791 TL | 8,338 TL |

LightGBM has the lowest cross-validated error, and LASSO comes close enough (RMSE 0.3336 against 0.3118) to
be chosen as the primary model for its interpretability.

**Back to TL.** A prediction of log income, exponentiated, estimates the median and not the mean. The reports
apply a smearing correction for this step. The notebook here uses the plain exponential.

**Calibration.** Test-set applicants were sorted by predicted income and cut into ten groups. Mean predicted
and mean actual income stay close across the range, so the model orders applicants correctly from low to
high income (LightGBM, December 2025 run).

<p align="center">
  <img width="100%" src="figures/calibration_by_decile.png" alt="Mean actual and mean predicted income in each decile of predicted income">
</p>

**By segment.** Errors were also compared across employment status and education level. Some groups are
clearly harder to predict than others, which the detailed report reads as a case for segment-specific
refinement.

*Read more: short report 3 (validation); detailed report 4.5.9 (pages 78 to 83) and 4.6 (page 86).*

## 8. What drives the prediction

Importance was computed for every model and rescaled so that the top feature in each model is 1.
[Notebook 9.5, 9.6 and 10.4]

<p align="center">
  <img width="100%" src="figures/feature_importance_across_models.png" alt="Heatmap of relative feature importance across five models">
</p>

- **Occupation** is at or near the top in four of the five models.
- **Credit card limits** (total and maximum) carry most of the bureau signal.
- **Declared income** ranks high in the tree ensembles, in the transformed form described in the next section.
- Bureau score, tenure with the bureau and utilisation follow.

With every field available, the single strongest predictor is the bank's own "affordable instalment" figure,
and that is the version shown in the short report. The importance and interaction analyses were also run
without that field and its transforms, to see what the remaining data says on its own. The heatmap above is
from that run.

*Read more: short report 3, figures 4 and 5; detailed report 4.4.6, pages 51 to 56.*

## 9. Error analysis and consistency features

Once the average metrics stopped improving, the team looked at the largest individual errors. They were not
scattered at random.

<p align="center">
  <img width="100%" src="figures/inconsistency_diagnostics.png" alt="Largest prediction errors by total credit card limit and verified income, bubble size showing the gap between declared and verified income">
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

The code for this step is not in the notebook here.

*Read more: detailed report 4.5.10 and 4.5.11, pages 83 to 86. The table of the twenty largest errors
(figure 80) is replaced by a note in the public copy, because it listed individual applicants.*

## 10. Delivery

**Decision-support app.** The model was delivered as an R Shiny application with five pages: single
prediction from a form, batch prediction from a CSV or Excel upload with export, model comparison, model
information, and a user guide. The analyst can choose OLS, LASSO or LightGBM and compare them. The code is in
[`shiny/dss/app.R`](../shiny/dss/app.R).

<p align="center">
  <img width="100%" src="figures/app.png" alt="The prediction page of the decision-support app, with the sidebar, the model selector and the applicant fields">
</p>

<p align="center">
  <img width="100%" src="figures/app_result.png" alt="The result area of the app: predicted monthly income with an interval, four context tiles and the three models side by side">
</p>

In this repository the app starts in demo mode, because the fitted models are not published, so the amounts
in the two images are placeholders.

**Where it sits.** The bank runs credit decisions through a rule-based decisioning platform. The model is
designed as an income estimation layer in front of it: it reads fields the bank already stores and returns a
predicted monthly net income for the existing limit calculation. Its output is a signal for the credit
analyst, who keeps the final decision.

**Rollout.** The plan was a shadow period in which the model scores incoming applications without affecting
decisions, while e-Devlet verification continues and provides the ground truth for comparison.

**Portfolio run.** In April 2026 one batch run scored 19,963 customers in under a minute. Median predicted
income was 55,638 TL, and the predictions of the three models were almost perfectly correlated (poster).

*Read more: short report 4 (integration and implementation).*

## 11. Limits

- **The target is imperfect.** Verified income is formal salary only. A model trained on it learns to
  predict formal salary, and total income is exactly what the bank cannot observe.
- **Few labelled rows.** Only applicants with a plausible verified income can be used for training.
- **The explainable model gives up some accuracy.** On the cross-validated log scale LASSO trails LightGBM
  (RMSE 0.334 against 0.312).
- **Errors grow with income.** The variance is not constant, and the highest incomes are under-predicted.
- **The documents do not all quote the same figures.** They were written at different stages. This page
  follows the short report (proposed LASSO model, 27.6% MAPE). The poster headlines LightGBM at 33.6% and
  shows higher errors for the linear models, and a LightGBM plot in the December presentation is labelled 23%.
- **Location is a weak signal on its own.** The correlation between provincial rent and income is 0.038.
- **No out-of-time test in this repository.** The split is random within one extract.

## Sources

- [Short report](reports/HYFGT_booklet_report.pdf): data preparation, final specification, Tables 1 and 2,
  verification and validation, integration, the decision-support app.
- [Detailed report](reports/HYFGT_first_progress_report.pdf): exploratory analysis, feature modifications,
  LASSO and reduced OLS, diagnostics, interactions, location, error analysis, and the December 2025 figures.
- [Progress presentation](reports/HYFGT_second_progress_presentation.pdf) and
  [handout](reports/HYFGT_second_progress_handout.pdf): the later feature importance and the consistency
  features.
- [Poster](HYFGT_poster.pdf): the portfolio run.
