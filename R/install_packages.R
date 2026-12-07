# Installs the R packages used by income-prediction.qmd and the two Shiny apps.
# Run once:  Rscript R/install_packages.R

pkgs <- c(
  # data handling and plotting
  "tidyverse", "readxl", "scales", "patchwork", "visdat", "knitr", "kableExtra", "DiagrammeR",
  # modelling framework and engines
  "tidymodels", "bonsai", "glmnet", "ranger", "kknn", "rpart.plot", "xgboost", "lightgbm", "doParallel",
  # diagnostics and interpretation
  "car", "MASS", "broom", "vip", "pdp", "ineq",
  # Shiny apps
  "shiny", "bslib", "DT"
)

missing <- setdiff(pkgs, rownames(installed.packages()))
if (length(missing) > 0) {
  install.packages(missing, repos = "https://cloud.r-project.org")
} else {
  message("All packages are already installed.")
}
