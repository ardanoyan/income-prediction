# Customer income prediction for a digital bank

Hayat Finans, a digital bank in Türkiye, sets every credit limit from the applicant's income. Its own income
estimate was a rule-based multiplier model, and on the test data it missed verified income by 171.2% on
average. For our senior design project (IE 477/478, Industrial Engineering, Bilkent University,
2025-2026) a team of six built a model that estimates monthly net income from what the bank already holds
at application time: credit bureau (KKB) records, demographics and where the applicant lives.
**The best model brought the error down to 33.6%, about five times lower.**

| Held-out test set | Bank's multiplier rule | LightGBM (this project) | Change |
|---|---:|---:|---:|
| MAPE | 171.2% | 33.6% | 5.1x lower |
| RMSE | 99,504 TL | 18,007 TL | 81.9% lower |
| MAE | 51,791 TL | 10,154 TL | 80.4% lower |
| R² | 0.08 | 0.64 | |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/mape_by_model_dark.svg">
  <img src="docs/figures/mape_by_model_light.svg" alt="Test-set MAPE by model: bank's multiplier rule 171.2%, OLS about 108%, LASSO about 86%, random forest about 47%, XGBoost about 41%, LightGBM 33.6%" width="760">
</picture>

The headline number belongs to LightGBM, which we used as the accuracy benchmark. The bank needed a model it
could explain to its regulator, so the model recommended in the delivered tool is the LASSO-selected linear
regression, and the tool lets a credit analyst run OLS, LASSO and LightGBM side by side.

**In this repository:** the modelling notebook, two Shiny apps and the deployment helper (the parts I wrote),
a [step-by-step methodology](docs/methodology.md) with the figures, and the [project reports](docs/reports/).
The bank's data is confidential and is not here. A script writes synthetic data with the same schema so that
everything still runs.

## Contents

- [The problem](#the-problem)
- [Approach](#approach)
- [Results](#results)
- [What is in the repository](#what-is-in-the-repository)
- [Running it](#running-it)
- [Reports](#reports)
- [Team and my part](#team-and-my-part)
- [Data and confidentiality](#data-and-confidentiality)

## The problem

The bank works only through digital channels. It reads an applicant's income from the state e-Devlet system,
which returns the formal salary record held by social security. That has three weaknesses:

- **It is a single point of failure.** If the integration is down, the credit process stops.
- **It sees only formal salary.** Rental, self-employment and investment income do not appear, so many
  applicants look poorer than they are and are offered less credit than they could repay.
- **The estimate used alongside it was weak.** The bank's multiplier model had a 171.2% MAPE against
  verified income.

The plot below shows the gap the project started from. Applicants' declared income keeps rising, while the
income verified through e-Devlet flattens out near 30,000 TL.

<p align="center">
  <img src="docs/figures/declared_vs_verified_income.png" alt="Declared income against e-Devlet verified income, with a LOESS smoother that flattens near 30,000 TL" width="430">
</p>

The goal was an income model that does not depend on that single record, uses only data the bank already has,
and stays explainable enough for the banking regulator (BDDK), which requires income models to be auditable.

## Approach

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/pipeline_dark.svg">
  <img src="docs/figures/pipeline_light.svg" alt="Pipeline: bank extract, cleaning, feature engineering with provincial rent, 80/20 split with 10-fold cross-validation, an explainable track and a predictive track, comparison on the held-out test set, then error analysis and a decision-support app" width="760">
</picture>

1. **Clean and guard against leakage.** The extract marks missing values with sentinel codes such as
   `-999999`. Those become proper missing values. Every column that carries the target or a decision made after
   it (e-Devlet fields, the bank's own modelled income, final limits) is removed before modelling.
2. **Model log income.** Income is strongly right-skewed, so the target is the logarithm of verified net
   income, and errors are reported back in TL. Verified incomes below a 23,000 TL minimum-wage floor are
   treated as reporting errors and excluded.
3. **Engineer features the data asks for.** Income rises with age until the early forties and then falls, so
   age enters with a squared term. Card limits show diminishing returns, so they enter in logs. Highly
   correlated bureau fields are combined into ratios or dropped.
4. **Add location.** Average rent of the applicant's province (81 provinces, from public rent data) acts as a
   proxy for regional cost of living and earning power.
5. **Run two tracks.** A linear track for explanation (OLS diagnostics, LASSO selection, a reduced OLS with
   every VIF at most 10) and a predictive track (tree, random forest, k-NN, XGBoost, LightGBM), all compared
   with the same 10-fold cross-validation and the same held-out test set.
6. **Study the largest errors.** The worst misses were not random. They came from applicants whose card limits,
   declared income and verified income contradict each other, and that led to a set of consistency features.

Each step, with its figures and the numbers behind it, is in [docs/methodology.md](docs/methodology.md).

## Results

### Accuracy

The table at the top compares the old rule with LightGBM on the held-out test set. The cross-validated
comparison of all models, on the log-income scale, is below (final booklet report, Table 1).

| Model | R² | RMSE (log) | MAE (log) |
|---|---:|---:|---:|
| LightGBM | 0.4973 | 0.3118 | 0.2486 |
| XGBoost | 0.4760 | 0.3200 | 0.2610 |
| Random forest | 0.4515 | 0.3335 | 0.2748 |
| LASSO regression | 0.4241 | 0.3336 | 0.2757 |
| OLS regression | 0.3977 | 0.3421 | 0.2786 |
| Decision tree | 0.3694 | 0.3642 | 0.2882 |
| k-NN | 0.1601 | 0.4201 | 0.3268 |

R² here is the squared correlation between actual and out-of-fold predicted log income. The linear models sit
close to the tree ensembles on this scale, which is what made an explainable model a realistic choice.

### What drives the prediction

Occupation was the strongest signal in almost every model, and credit card limit the most useful bureau
variable. Declared income mattered too, though as a credibility signal and not as a number to trust directly.

<p align="center">
  <img src="docs/figures/feature_importance_across_models.png" alt="Heatmap of relative feature importance across decision tree, random forest, LASSO, XGBoost and LightGBM" width="760">
</p>

### Where the model fails, and why

Plotting the largest errors by card limit and verified income showed two patterns. One group has very high
card limits and low verified income (limit inflation). The other has high income and a low card limit
(hidden wealth). Both reflect how the credit market behaves and are not data errors, so we kept those
applicants in the data and described them to the model instead: the gap between declared income and card
limits, utilisation weighted by limit, and an Isolation Forest anomaly score.

<p align="center">
  <img src="docs/figures/inconsistency_diagnostics.png" alt="Largest prediction errors plotted by total credit card limit and verified income, with limit inflation and hidden wealth cases highlighted" width="760">
</p>

### Run on the bank's portfolio

In April 2026 the decision-support app scored 19,963 customers in one batch run in under a minute. The
predictions of the three models were almost perfectly correlated, and the median predicted income was
55,638 TL.

### A note on the numbers

The reports were written at different stages of the project and do not all quote the same figures. For
the new model's MAPE the poster gives 33.6%, the booklet abstract 27.6% and a LightGBM plot in the
presentation 23%. This README uses the poster's figures throughout, because the poster is the one document
that reports MAPE, RMSE, MAE and R² together for both the old rule and the new model.

## What is in the repository

```
income-prediction.qmd            the analysis notebook (Quarto, R, tidymodels)
scripts/make_synthetic_data.py   writes synthetic data with the original schema (run this first)
scripts/make_readme_figures.py   redraws the two vector figures in this README
R/save_model_for_deployment.R    saves the fitted models and recipe for the app
R/install_packages.R             installs the R packages the notebook and apps need
shiny/dss/app.R                  decision-support app: single and batch prediction with OLS, LASSO and
                                 LightGBM, model info and a user guide; runs in demo mode until fitted
                                 models are placed in shiny/dss/deployment/
shiny/extreme_values/            small app showing how trimming extreme incomes changes a linear fit
docs/methodology.md              the analysis step by step, with figures
docs/figures/                    figures used in this README and in the methodology
docs/reports/                    booklet report, progress presentation, handout
docs/HYFGT_poster.pdf            project poster (Turkish)
data/                            generated files land here (ignored by git)
```

How the notebook is organised:

| Sections | What happens |
|---|---|
| 1 to 3 | Libraries, loading, sentinel codes to missing values, missing-value map |
| 4 to 5 | Exploratory analysis: income distribution, Lorenz curve, age, bureau score, utilisation, education, employment, correlations; rent merged by province |
| 6 | Full OLS and its diagnostics, LASSO feature selection, LASSO-screened reduced OLS, assumption checks, transformations, partial residual plots |
| 7 to 8 | Age by education, partial dependence, outlier and influence tests, residual diagnostics |
| 9 | Train/test split, null model, model specifications, 10-fold cross-validation, test-set metrics in TL, feature importance, error analysis by segment |
| 10 | LASSO tuning, coefficient paths, importance compared across models |
| 11 | Rent and income: correlation, quartiles, effect in the regression |

The notebook covers the pipeline up to the model comparison. The work done afterwards (screening of more than
2,500 pairwise interactions, the consistency features, the Isolation Forest score and the smearing correction
for converting log predictions to TL) is documented in the [reports](docs/reports/) and is not part of this
notebook, which converts back with a plain exponential.

## Running it

```bash
python scripts/make_synthetic_data.py        # needs pandas, numpy, openpyxl
Rscript R/install_packages.R                 # once
quarto render income-prediction.qmd
Rscript -e 'shiny::runApp("shiny/extreme_values")'
Rscript -e 'shiny::runApp("shiny/dss")'
```

The synthetic file keeps the original 123 column names, including the Turkish ones, so the notebook runs
unchanged. The income in it follows a planted relationship with age, bureau score, card limit, education,
employment and city, so the numbers it produces are illustrative only. The real results are the ones quoted
above.

## Reports

| Document | What it is |
|---|---|
| [Methodology](docs/methodology.md) | The analysis step by step, written for this repository |
| [Booklet report](docs/reports/HYFGT_booklet_report.pdf) | Final 10-page article written for the department's project booklet, 2026 (abstract in Turkish and English) |
| [Progress presentation](docs/reports/HYFGT_second_progress_presentation.pdf) | 24 slides for the second course-coordinator meeting, winter 2025-2026 |
| [Progress handout](docs/reports/HYFGT_second_progress_handout.pdf) | Two-page summary of what changed between the first and second meetings |
| [Poster](docs/HYFGT_poster.pdf) | Final project poster, 2026 (Turkish) |

<p align="center">
  <a href="docs/HYFGT_poster.pdf"><img src="docs/poster.png" alt="Project poster" width="380"></a>
</p>

## Team and my part

HYFGT, group 2: Nazlican Akman, Orkun Arslan, Selvi Ecem Civelek, Arda Noyan Karasoglu, Sima Unver and
Goze Yilmaz. Academic advisor Prof. Dr. Savas Dayanik (Bilkent University), industry advisor Alperen Dogan
(Hayat Finans).

My part was the data and the models. I led the exploratory analysis and feature transformation work, built
the modelling pipeline in R (tidymodels) with the model comparison, and built the decision-support app. The
code in this repository is the part I wrote. Teammates led the problem analysis, the literature review and
first Python prototypes, verification, validation and the pilot study, and worked on the data quality checks.
The reports in `docs/reports/` are the team's joint work.

## Data and confidentiality

The project ran on the bank's own customer extract, and every result quoted here comes from that data. The
extract is confidential and is not in this repository. The figures are charts from the team's reports, and
no customer records are published. To let the code run, `scripts/make_synthetic_data.py` generates a table
with the same schema from simple parametric distributions; nothing in it is derived from real customers.
