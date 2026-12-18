# Rental case study — dashboard-matched, data-derived charts

This update uses three **real analytical charts generated from the published synthetic source tables** (`Data/customers.txt`, `Data/rentals.txt`, `Data/payments.txt`) in the `rental-business-analytics` GitHub repository. They are programmatic exports, not AI-generated images and not decorative illustrations.

## What the page now shows

- One actual screenshot of the Streamlit Weekly Performance application.
- Three investigations: successful collections by month, failed-payment value by tenure, and post-rental-end payment records split by success/failure status.
- One chart for each business question, with one consistent plotting canvas and no repeated dashboard screenshots.
- Short business interpretations, a limited supporting-analysis note, implementation summary and GitHub links.

## Visual consistency

The charts use the exact palette from `Dashboard_Automation_Workflow/src/theme.py`:

- Blue: `#4779A8`
- Green: `#3F806B`
- Red: `#B51218`
- White plot surface: `#FFFFFF`
- Grid: `#EAEAEA`
- Dashboard text: `#252525` / muted `#686868`

All three charts are 1600 × 720 pixels, use Arial-compatible typography, and follow the dashboard's white plotting area, light grid, simple axes and status colours.

## Apply to the portfolio

1. Extract this ZIP into the root of your existing `suyashhh-yadav.github.io` repository, replacing `rental-business-analytics.html` and the files under `assets/images/` when prompted.
2. Run from CMD in the portfolio repository root:

   ```cmd
   py refine_rental_case_study.py
   ```

3. Preview:

   ```cmd
   start rental-business-analytics.html
   ```

4. Refresh the Git index for the page and image changes:

   ```cmd
   git add -A rental-business-analytics.html assets/images/
   git status
   git diff --cached --stat
   git diff --cached --check
   ```

The refinement script checks that the case-study uses exactly four visuals, verifies all three chart dimensions, confirms the page contains no company-specific reference, and removes seven unused/repetitive images from the previous integration. It does not modify `index.html`, the homepage project card, the metrics ribbon, CSS or JavaScript.

## Reproducible chart source

The standalone `generate_case_study_charts.py` supplied with this update accepts the source-data and output directories as arguments. It recalculates all three charts from the actual CSV tables and validates the key totals before saving the PNGs.
