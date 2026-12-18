# Suyash Yadav — Data Analytics Portfolio

A zero-build static portfolio published with GitHub Pages. The site uses HTML, CSS and vanilla JavaScript; there is no npm install or frontend build step.

## Live website

- Portfolio: https://suyashhh-yadav.github.io/
- Repository: https://github.com/Suyashhh-yadav/suyashhh-yadav.github.io

## Website structure

```text
.
├── index.html
├── rental-business-analytics.html
├── advertising-performance-analysis.html
├── olist-ecommerce-analysis.html
├── kickstarter-crowdfunding-analysis.html
├── privacy.html
├── publish_resume.bat              # One-click Windows resume publisher
├── README.md
├── assets/
│   ├── css/
│   │   ├── style.css
│   │   └── analytics-consent.css
│   ├── js/
│   │   ├── main.js
│   │   └── analytics.js
│   ├── docs/
│   │   └── SuyashYadav_DA.pdf      # Single canonical resume PDF
│   └── images/                     # Dashboard screenshots and case-study charts
└── _maintenance/                   # Source tools and project documentation; not site content
```

## Portfolio pages

| Page | Purpose |
|---|---|
| `index.html` | Homepage, experience, skills, featured projects and contact details |
| `rental-business-analytics.html` | Rental business analytics case study |
| `advertising-performance-analysis.html` | Advertising performance and ROAS case study |
| `olist-ecommerce-analysis.html` | Olist e-commerce case study |
| `kickstarter-crowdfunding-analysis.html` | Kickstarter crowdfunding case study |
| `privacy.html` | Analytics consent and privacy information |

## Assets and shared behaviour

- `assets/css/style.css` contains the site's shared visual styles.
- `assets/css/analytics-consent.css` styles the analytics consent notice.
- `assets/js/main.js` handles navigation, reveal effects, dashboard lightboxes, contact interactions and resume cache-busting.
- `assets/js/analytics.js` handles consent-aware GA4 loading and portfolio events.
- `assets/images/` contains only website-referenced screenshots and charts, plus retained source visuals.
- `assets/docs/SuyashYadav_DA.pdf` is the only resume file used by the website and publisher.

## Update the resume — one click

1. Open `assets/docs/`.
2. Replace `SuyashYadav_DA.pdf` with the new PDF, keeping that exact filename. You can delete the old PDF first and copy the new file into the same location.
3. Double-click `publish_resume.bat` in the repository root.

The publisher reads that fixed file automatically (no file picker), validates the PDF, synchronizes local `main` with GitHub, stages and commits only `assets/docs/SuyashYadav_DA.pdf`, then pushes to `origin/main`. It does not edit HTML or JavaScript during routine updates.

The publisher requires Git, Python 3, working Git authentication and permission to push directly to `main`. It stops if other tracked files have uncommitted changes. If GitHub rejects direct pushes because of branch protection, the commit remains local and must be published through a pull request.

## Update website content

For normal website, case-study or asset changes:

1. Create a feature branch from the latest `main`.
2. Make the intended changes and preview locally.
3. Stage only the files relevant to that change; do not use `git add .`.
4. Run `git diff --cached --check`, commit and push the feature branch.
5. Open and merge a pull request into `main`.

## Preview locally

From the repository root:

```cmd
python -m http.server 8000
```

Open `http://localhost:8000/` and stop the server with `Ctrl+C` when finished.

## Maintenance tools and project notes

Development scripts and implementation notes are grouped under `_maintenance/`:

- `resume-publisher/` — active one-click resume publisher and its instructions.
- `chart-sources/` — reproducible source scripts for rental and advertising charts.
- `project-documentation/` — chart provenance, case-study refinement notes and GA4 implementation notes.
- `repository-audit/` — read-only repository audit utility and cleanup script.

The `_maintenance/` directory is intentionally prefixed with an underscore. GitHub Pages' default Jekyll processing excludes underscore-prefixed folders from the published site while they remain available in the GitHub repository.

## Important path rule

The website is a static site. Keep the published HTML page names and all `assets/` paths stable unless every reference is deliberately updated and tested. Do not move website pages, live CSS/JS files or referenced images into `_maintenance/`.
