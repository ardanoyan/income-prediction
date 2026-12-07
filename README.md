<p align="center">
  <img src="docs/figures/hero.svg" width="100%" alt="Customer income prediction. Senior design project, Bilkent University with Hayat Finans, 2025-2026. On the held-out test set the proposed LASSO model has a mean absolute percentage error of 27.6% against 171.2% for the bank's existing model, which is 83.9% lower. RMSE falls from 99,504 TL to 10,089 TL and MAE from 51,791 TL to 8,338 TL. Seven models were compared with 10-fold cross-validation.">
</p>

<p align="center">
  <a href="#results"><b>Results</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#how-it-works"><b>How it works</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#the-decision-support-app"><b>The app</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="docs/reports/HYFGT_booklet_report.pdf"><b>Short report</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="docs/methodology.md"><b>Methodology</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#running-it"><b>Run it</b></a>
</p>

Hayat Finans, a digital bank in Türkiye, sets every credit limit from the applicant's income. Its existing
income model missed verified income by 171.2% on average. For our senior design project (IE 477/478,
Industrial Engineering, Bilkent University, 2025-2026) a team of six built a model that estimates monthly net
income from what the bank already holds at application time: credit bureau (KKB) records, demographics and
where the applicant lives. **The proposed model brought the error down to 27.6%**, and it reached the bank as
a decision-support app.

<table>
  <tr>
    <td width="25%" valign="top"><b>My part</b><br>The exploratory analysis, the modelling pipeline in R and the decision-support app. The code here is the part I wrote.</td>
    <td width="25%" valign="top"><b>Stack</b><br>R, tidymodels, glmnet, LightGBM, XGBoost, Quarto and Shiny. Python for the synthetic data.</td>
    <td width="25%" valign="top"><b>Data</b><br>The bank's own application records. They are confidential, so a script writes synthetic data with the same schema.</td>
    <td width="25%" valign="top"><b>Read</b><br><a href="docs/reports/HYFGT_booklet_report.pdf">Short report</a>, 15 minutes<br><a href="docs/methodology.md">Methodology</a>, 30 minutes<br><a href="docs/reports/HYFGT_first_progress_report.pdf">Detailed report</a>, 158 pages</td>
  </tr>
</table>

## The problem

The bank works only through digital channels. It reads an applicant's income from the state e-Devlet system,
which returns the formal salary record held by social security. That has three weaknesses:

- **It is a single point of failure.** If the integration is down, the credit process stops.
- **It sees only formal salary.** Rental, self-employment and investment income do not appear, so many
  applicants look poorer than they are and are offered less credit than they could repay.
- **The estimate used alongside it was weak.** The bank's existing income model had a 171.2% MAPE against
  verified income.

The plot below shows the gap the project started from. Applicants' declared income keeps rising, while the
income verified through e-Devlet flattens out near 30,000 TL.

<p align="center">
  <img src="docs/figures/declared_vs_verified_income.png" width="100%" alt="Declared income against e-Devlet verified income, with a LOESS smoother that flattens near 30,000 TL">
</p>

The goal was an income model that does not depend on that single record, uses only data the bank already has,
and stays explainable enough for the banking regulator (BDDK), which requires income models to be auditable.

## How it works

<p align="center">
  <img src="docs/figures/pipeline.svg" width="100%" alt="The pipeline in six steps: the bank's extract; cleaning and removal of leakage; feature engineering with provincial rent; an explainable track with OLS and LASSO; a predictive track with tree, random forest, k-NN, XGBoost and LightGBM on the same folds; evaluation on the held-out test set and delivery as a Shiny app">
</p>

1. **Start from what the bank holds.** One extract of application records with 123 fields: credit bureau
   variables, demographics and location.
2. **Clean and guard against leakage.** The extract marks missing values with sentinel codes such as
   `-999999`. Those become proper missing values. Every column that carries the target or a decision made after
   it (e-Devlet fields, the bank's own modelled income, final limits) is removed before modelling.
3. **Engineer the features the data asks for.** Income is strongly right-skewed, so the target is the logarithm
   of verified net income, and errors are reported back in TL. Income rises with age until the early forties and
   then falls, so age enters with a squared term. Card limits enter in logs and ratios. Average rent of the
   applicant's province (81 provinces, public rent data) stands in for regional cost of living.
4. **Run an explainable track.** OLS diagnostics, LASSO selection, then a reduced linear model with every VIF
   at most 10.
5. **Run a predictive track.** Decision tree, random forest, k-NN, XGBoost and LightGBM, compared with the
   same 10-fold cross-validation and the same held-out test set as the linear models.
6. **Evaluate, study the errors, deliver.** The worst misses were not random. They came from applicants whose
   card limits, declared income and verified income contradict each other, and that led to a set of consistency
   features. The result went to the bank as an app.

Each step, with its figures and the numbers behind it, is in [docs/methodology.md](docs/methodology.md).

## Results

<p align="center">
  <img src="docs/figures/models.svg" width="100%" alt="Seven models under the same 10-fold cross-validation on log income. R squared: LightGBM 0.4973, XGBoost 0.4760, random forest 0.4515, LASSO regression 0.4241, OLS regression 0.3977, decision tree 0.3694, k-NN 0.1601. LightGBM is the accuracy benchmark and LASSO regression is the proposed model.">
</p>

LightGBM is the most accurate, but the linear models sit close to the tree ensembles, which is what made an
explainable model a realistic choice. The proposed model is a LASSO-selected linear regression. LightGBM was
kept as the accuracy benchmark, because the bank needed a model it could explain to its regulator. The tool
delivered to the bank recommends the linear model and lets a credit analyst run OLS, LASSO and LightGBM side
by side.

On the held-out test set, with predictions converted back to TL (short report, Table 2):

| | Existing model | Proposed LASSO model | Change |
|---|---:|---:|---:|
| MAPE | 171.2% | **27.6%** | 83.9% lower |
| RMSE | 99,504 TL | **10,089 TL** | 89.9% lower |
| MAE | 51,791 TL | **8,338 TL** | 83.9% lower |

<details>
<summary>The cross-validation results as a table (short report, Table 1)</summary>
<br>

| Model | R² | RMSE (log) | MAE (log) |
|---|---:|---:|---:|
| LightGBM | 0.4973 | 0.3118 | 0.2486 |
| XGBoost | 0.4760 | 0.3200 | 0.2610 |
| Random forest | 0.4515 | 0.3335 | 0.2748 |
| LASSO regression | 0.4241 | 0.3336 | 0.2757 |
| OLS regression | 0.3977 | 0.3421 | 0.2786 |
| Decision tree | 0.3694 | 0.3642 | 0.2882 |
| k-NN | 0.1601 | 0.4201 | 0.3268 |

R² here is the squared correlation between actual and out-of-fold predicted log income.

</details>

### What drives the prediction

With every field available, the strongest predictor is the bank's own figure for the instalment an applicant
can afford, with occupation next in the boosted models (short report, figures 4 and 5). The heatmap below is
from a run without that field, to see what the remaining data says on its own. Occupation
leads in four of the five models, credit card limits carry most of the bureau signal, and declared income
matters as a credibility signal, not as a number to trust directly.

<p align="center">
  <img src="docs/figures/feature_importance_across_models.png" width="100%" alt="Heatmap of relative feature importance across decision tree, random forest, LASSO, XGBoost and LightGBM">
</p>

### Where the model fails, and why

Plotting the largest errors by card limit and verified income showed two patterns. One group has very high
card limits and low verified income (limit inflation). The other has high income and a low card limit
(hidden wealth). Both reflect how the credit market behaves and are not data errors, so we kept those
applicants in the data and described them to the model instead: the gap between declared income and card
limits, utilisation weighted by limit, and an Isolation Forest anomaly score.

<p align="center">
  <img src="docs/figures/inconsistency_diagnostics.png" width="100%" alt="Largest prediction errors plotted by total credit card limit and verified income, with limit inflation and hidden wealth cases highlighted">
</p>

### A note on the numbers

The numbers on this page follow the short report, the final written account (10 April 2026), which evaluates
the proposed LASSO model against the bank's existing model. The other documents were prepared at other points
in the project and quote different test-set figures. The poster headlines LightGBM (33.6% MAPE, 18,007 TL
RMSE, R² 0.64) and shows higher errors for the linear models than the report does, and a LightGBM plot in the
December presentation is labelled 23%.

## The decision-support app

The model reached the bank as a decision-support app written in R Shiny. A credit analyst enters one
applicant on a form or uploads a file of applicants, picks a model, and gets a predicted monthly income with
the context needed to judge it. The model is designed as an income estimation layer in front of the bank's
existing decisioning platform, and the analyst keeps the final decision.

<p align="center">
  <img src="docs/figures/app.png" width="100%" alt="The prediction page of the decision-support app: a sidebar with five pages (predict income, batch prediction, model comparison, model info, user guide), a model selector with LightGBM, OLS and Lasso, and two panels of applicant fields">
</p>

The app has five pages: single prediction, batch prediction from a CSV or Excel file, model comparison,
model information and a user guide. After a prediction the analyst sees the estimate with an interval, the
income segment it falls in, and what the other two models say about the same applicant.

<p align="center">
  <img src="docs/figures/app_result.png" width="100%" alt="The result area of the app: the predicted monthly income with a 95% interval, four tiles for income segment, credit score, card utilisation and payment capacity, and the predictions of LightGBM, OLS and Lasso side by side">
</p>

Both images show the code in [`shiny/dss`](shiny/dss/app.R) running from this repository. The fitted models
are not published, so the app starts in demo mode and the amounts on screen are placeholders, not model
output. The screenshots in the short report show a different layout of the same app.

In April 2026 the app scored 19,963 customers in one batch run in under a minute. The predictions of the
three models were almost perfectly correlated, and the median predicted income was 55,638 TL (poster).

## Reports

<table>
  <tr>
    <td width="25%" valign="top">
      <a href="docs/reports/HYFGT_booklet_report.pdf"><img src="docs/figures/cover_short_report.png" alt="First page of the short report"></a>
      <b><a href="docs/reports/HYFGT_booklet_report.pdf">Short report</a></b><br>
      <sub>14 pages, 10 April 2026. The final account: problem, method, results and the tool delivered to the bank. Abstract in Turkish and English. Start here.</sub>
    </td>
    <td width="25%" valign="top">
      <a href="docs/reports/HYFGT_first_progress_report.pdf"><img src="docs/figures/cover_detailed_report.png" alt="Title page of the detailed report"></a>
      <b><a href="docs/reports/HYFGT_first_progress_report.pdf">Detailed report</a></b><br>
      <sub>158 pages, 24 December 2025. Literature review, solution approach, verification, validation plan, work packages, and the notebook code as an appendix.</sub>
    </td>
    <td width="25%" valign="top">
      <a href="docs/reports/HYFGT_second_progress_presentation.pdf"><img src="docs/figures/cover_presentation.png" alt="First slide of the progress presentation"></a>
      <b><a href="docs/reports/HYFGT_second_progress_presentation.pdf">Progress presentation</a></b><br>
      <sub>24 slides for the second course-coordinator meeting, winter 2025-2026. A <a href="docs/reports/HYFGT_second_progress_handout.pdf">two-page handout</a> goes with it.</sub>
    </td>
    <td width="25%" valign="top">
      <a href="docs/HYFGT_poster.pdf"><img src="docs/figures/cover_poster.png" alt="Top of the project poster"></a>
      <b><a href="docs/HYFGT_poster.pdf">Poster</a></b><br>
      <sub>Final project poster, 2026, in Turkish. Also as an <a href="docs/poster.png">image</a>.</sub>
    </td>
  </tr>
</table>

[Methodology](docs/methodology.md) is the analysis step by step, written for this repository: each modelling
decision with the figure behind it, and the limits of the work. [docs/reports](docs/reports/) has a reading
guide to the detailed report by section and page.

## What is in the repository

```
income-prediction.qmd            the analysis notebook (Quarto, R, tidymodels)
scripts/make_synthetic_data.py   writes synthetic data with the original schema (run this first)
scripts/make_readme_figures.py   draws the figures on this page
R/save_model_for_deployment.R    saves the fitted models and recipe for the app
R/install_packages.R             installs the R packages the notebook and apps need
shiny/dss/app.R                  decision-support app: single and batch prediction, model
                                 comparison, model info, user guide; in demo mode until fitted
                                 models are placed in shiny/dss/deployment/
shiny/extreme_values/            small app: how trimming extreme incomes changes a linear fit
docs/methodology.md              the analysis step by step, with figures
docs/figures/                    figures used on this page and in the methodology
docs/reports/                    short report, detailed report, progress presentation, handout
docs/HYFGT_poster.pdf            project poster (Turkish)
data/                            generated files land here (ignored by git)
```

<details>
<summary>How the notebook is organised</summary>
<br>

| Sections | What happens |
|---|---|
| 1 to 3 | Libraries, loading, sentinel codes to missing values, missing-value map |
| 4 to 5 | Exploratory analysis: income distribution, Lorenz curve, age, bureau score, utilisation, education, employment, correlations; rent merged by province |
| 6 | Full OLS and its diagnostics, LASSO feature selection, LASSO-screened reduced OLS, assumption checks, transformations, partial residual plots |
| 7 to 8 | Age by education, partial dependence, outlier and influence tests, residual diagnostics |
| 9 | Train/test split, null model, model specifications, 10-fold cross-validation, test-set metrics in TL, feature importance, error analysis by segment |
| 10 | LASSO tuning, coefficient paths, importance compared across models |
| 11 | Rent and income: correlation, quartiles, effect in the regression |

</details>

The notebook covers the pipeline up to the model comparison. The work done afterwards (screening of more than
2,500 pairwise interactions, the consistency features, the Isolation Forest score and the smearing correction
for converting log predictions to TL) is documented in the [reports](docs/reports/) and is not part of this
notebook, which converts back with a plain exponential. The detailed report prints the notebook as it stood
on 24 December 2025 in its appendix.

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

## Team and my part

HYFGT, group 2: Nazlican Akman, Orkun Arslan, Selvi Ecem Civelek, Arda Noyan Karasoglu, Sima Unver and
Goze Yilmaz. Academic advisor Prof. Dr. Savas Dayanik (Bilkent University), industry advisor Alperen Dogan
(Hayat Finans).

My part was the data and the models. I led the exploratory analysis and feature transformation work (work
package 2), built the modelling pipeline in R with tidymodels and the model comparison (work package 4), and
built the decision-support app (work package 8). The code in this repository is the part I wrote. Teammates
led the problem analysis, the literature review and first Python prototypes, verification, validation and the
pilot study, and worked on the data quality checks. Section 6 of the detailed report describes the work
packages. The reports in `docs/reports/` are the team's joint work.

## Data and confidentiality

The project ran on the bank's own customer extract, and every result quoted here comes from that data. The
extract is confidential and is not in this repository. The charts are from the team's reports, set on a
common frame, and no customer records are published. One figure in the detailed report listed twenty
individual applicants; in the copy published here it is replaced by a note. To let the code run,
`scripts/make_synthetic_data.py` generates a table with the same schema from simple parametric distributions;
nothing in it is derived from real customers.
