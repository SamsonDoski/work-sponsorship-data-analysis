# Work Sponsorship Data Analysis / Screened Out Before the First Read

HON 4350, Data and Society in Practice. Working folder.

**Question.** In entry-level technology hiring, how closely does automated work
authorization screening track employers' actual sponsorship behavior?

**Status as of 14 December 2026.** Thirty postings collected and coded, joined
to national USCIS H-1B petition records, cross-tabulated. Headline result:
Cohen's kappa between what a posting signals and what the employer does is
-0.03, which is no better than chance.

---

## What goes where

| Folder | Holds |
| --- | --- |
| `codebook/` | The coding rules, versioned. Version 1 is frozen; version 2 is in use. `codebook_forms_v1.md` is a separate instrument for application forms. |
| `postings/raw/` | One text file per posting. URL, capture date, codes and quote at the top, then the posting text. |
| `data/` | The logs and the merged dataset. |
| `data/hub/` | USCIS Texas extracts as downloaded 10 November 2026, plus the two derived files the analysis is built on. Do not edit the raw extracts. |
| `data/hub_national/` | USCIS national extracts, all states, downloaded 14 December 2026. Used only for the posting-to-employer join. |
| `analysis/` | Scripts, their printed output, and the figures. Every number in the slides comes from here. |
| `workplan/` | Course deliverables: workplans and drafts. |

## The data files

| File | One row per | Notes |
| --- | --- | --- |
| `data/posting_log.csv` | posting | 35 rows, 30 with `in_sample = yes`. Carries both screen codes, the exclusion mechanism, the verbatim quote and the raw capture filename. |
| `data/form_log.csv` | application form | 11 rows. Covers P001 to P012 only. |
| `data/posting_hub_merge.csv` | in-sample posting | 30 rows. Posting code beside the employer's national petition counts, with the Hub's own employer name and tax identifier so the join can be audited. |
| `data/hub/derived_houston_tech_rows.csv` | petition row | 4,339 rows. Houston ZIP prefixes 770 to 775, NAICS 51 and 54. |
| `data/hub/derived_houston_tech_employers.csv` | employer | 1,717 employers with FY2024 to FY2026 activity. |

## Reproducing the analysis

Run from inside `analysis/`. Each script writes its own output file beside it.

1. `python3 hub_eda.py` reads `data/hub/`, writes `eda_output.txt`, the two
   derived datasets, and `fig1_distribution.png`, `fig2_quadrants.png`,
   `fig2b_scatter.png`, `fig3_trend.png`.
2. `python3 regression.py` writes `regression_output.txt`. Ordinary least
   squares written by hand, because the environment has neither SciPy nor
   statsmodels.
3. `python3 posting_hub_merge.py` reads `data/hub_national/` and
   `data/posting_log.csv`, writes `data/posting_hub_merge.csv`,
   `merge_output.txt` and `fig4_crosstab.png`. This is the cross-tabulation
   and Cohen's kappa.

Employers are joined to the Hub by exact employer name, resolved by hand for
all thirty. Tax identifier is recorded but is not a key: the Hub publishes only
the last four digits and they collide across unrelated employers.

## The one rule that matters

Capture the full posting text and the date the moment you log it. Postings get
taken down. An uncaptured posting cannot be verified later by you or anyone
else.

Naming for `postings/raw/`: `employer-slug_YYYY-MM-DD.txt`

Files ending `_FLAGGED` or `_EXCLUDED` are captured but not in the sample. The
reason is written at the top of each.

## Known gaps

- **Form checks cover 11 of 30 postings.** Everything from P013 onward is
  uncollected on the form layer.
- **Nine in-sample captures are pilot extracts, not full text.** alliantgroup,
  augmodo, citadel, fiscalnote, inca-digital, nokia, nov, singlestore and
  valiant-solutions are each under 1.1 KB and carry a footer saying so. The
  other twenty-one are complete postings.
- **No intercoder reliability statistic.** One coder so far. The kappa reported
  above measures posting against employer behavior, not coder against coder.
- **Kappa is a point estimate** with no confidence interval, which at n = 30 is wide.

