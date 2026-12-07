# Reports

Documents the team wrote during the project (IE 477/478, Bilkent University, 2025-2026, for Hayat Finans).
They are the team's joint work: Nazlican Akman, Orkun Arslan, Selvi Ecem Civelek, Arda Noyan Karasoglu,
Sima Unver and Goze Yilmaz, with Prof. Dr. Savas Dayanik as academic advisor and Alperen Dogan as industry
advisor.

## Which one to read

| Read this | If you want | Length |
|---|---|---|
| [Short report](HYFGT_booklet_report.pdf) | The whole project in one sitting, with the final results | 14 pages |
| [Detailed report](HYFGT_first_progress_report.pdf) | The reasoning behind every step, the literature and the code | 158 pages |
| [Poster](../HYFGT_poster.pdf) | The project on one page (Turkish) | 1 page |
| [Progress presentation](HYFGT_second_progress_presentation.pdf) | The story in slides, with the error analysis | 24 slides |

Start with the short report. Open the detailed report when you want to see how a particular step was done.
The [methodology page](../methodology.md) follows the same order and points to the matching section of each
report.

## The files

| File | What it is | When |
|---|---|---|
| [HYFGT_booklet_report.pdf](HYFGT_booklet_report.pdf) | **Short report.** Final article for the department's project booklet. Problem, solution approach, the model comparison (Table 1), the proposed model against the bank's existing model (Table 2), integration with the bank's systems, the decision-support app. Abstract in Turkish and English. | 10 April 2026 |
| [HYFGT_first_progress_report.pdf](HYFGT_first_progress_report.pdf) | **Detailed report.** First progress report, final version. Sections 1 to 3: the bank's system, the problem, literature review. Section 4: solution approach, verification, validation plan. Sections 5 and 6: results so far and work packages. Appendix from page 98: the full notebook code. | 24 December 2025 |
| [HYFGT_second_progress_presentation.pdf](HYFGT_second_progress_presentation.pdf) | Slides for the second course-coordinator meeting. Exploratory analysis, transformations, interaction effects, rent data, model comparison, error analysis, consistency features. | Slides dated 30 December 2025 |
| [HYFGT_second_progress_handout.pdf](HYFGT_second_progress_handout.pdf) | Two-page handout for the same meeting: what changed since the first meeting, month by month, with three key figures. | 7 January 2026 |
| [../HYFGT_poster.pdf](../HYFGT_poster.pdf) | Final project poster, in Turkish. The decision-support app and the portfolio run of April 2026. | 2026 |

## Finding your way in the detailed report

| Topic | Section | Page |
|---|---|---:|
| The bank's current system and the problem | 1 and 2 | 4 |
| Literature review | 3.1 | 8 |
| Assumptions and regulatory constraints | 4.1 and 4.2 | 25 |
| Exploratory analysis | 4.4.4 | 35 |
| Feature modifications and multicollinearity | 4.4.5 | 43 |
| Models, LASSO selection, tuning, importance | 4.4.6 | 45 |
| Improved linear model with interactions and splines | 4.4.7 | 56 |
| Location and rent | 4.4.8 | 59 |
| Residual diagnostics and transformations | 4.5.1 and 4.5.2 | 63 |
| Interaction effects | 4.5.3 | 70 |
| Error evaluation, calibration, segments | 4.5.9 | 78 |
| Largest errors and consistency features | 4.5.10 and 4.5.11 | 83 |
| Validation | 4.6 | 86 |
| Work packages and who did what | 6 | 92 |
| Notebook code | Appendix | 98 |

Page numbers are the ones printed on the pages.

## Notes

- The detailed report was written at the end of the first semester. The final results, the delivered tool and
  the comparison with the bank's existing model are in the short report.
- The documents were written at different stages, so some figures differ between them. The
  [README](../../README.md#a-note-on-the-numbers) says which ones this repository uses.
- No customer data is included. Figure 80 of the detailed report listed twenty individual applicants; in the
  copy published here that image is replaced by a note. Nothing else in the report is changed.
