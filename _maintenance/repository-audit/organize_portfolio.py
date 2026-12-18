from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESUME_NAME = "SuyashYadav_DA.pdf"
OLD_RESUME_FILES = [
    "assets/docs/Suyash_Yadav_Resume.pdf",
    "assets/docs/Suyash_Yadav_Resume_9f9a1c9ac0fe.pdf",
]
UNUSED_IMAGES = [
    "assets/images/01-raw-data-model.png",
    "assets/images/03-regional-rls.png",
    "assets/images/deloitte_dashboard.png",
    "assets/images/olist_dashboard.png",
]
OBSOLETE_DIRS = [
    "ad_portfolio_update",
    "portfolio_update_cards",
    "resume_updater_package",
]
OBSOLETE_FILES = [
    "apply_advertising_case_study.py",
    "apply_advertising_github_link.py",
    "apply_dashboard_image_placements.py",
    "apply_dashboard_image_placements_v2.py",
    "apply_ga4_tracking.py",
    "apply_olist_kickstarter_portfolio_update.py",
    "refine_rental_case_study.py",
    "setup_one_click_resume.py",
    "publish_resume.py",
    "README-ONE-CLICK-RESUME.txt",
    "update_resume.py",
    "update_resume.bat",
    "README-CHART-REFRESH.txt",
    "README-HOTFIX.txt",
    "README-INSTALL-DASHBOARD-PLACEMENT.txt",
    "README-INSTALL.txt",
    "README-RESUME-UPDATER.txt",
    "CHART_ASSET_REPAIR_INSTRUCTIONS.md",
    "PALETTE_UPDATE.md",
]
MOVE_MAP = {
    "generate_case_study_charts.py": "_maintenance/chart-sources/rental-business-analytics/generate_case_study_charts.py",
    "scripts/build_assets.py": "_maintenance/chart-sources/advertising-performance/build_assets.py",
    "portfolio_audit.py": "_maintenance/repository-audit/portfolio_audit.py",
    "CHARTS_PROVENANCE.md": "_maintenance/project-documentation/rental-business-analytics/CHARTS_PROVENANCE.md",
    "REFINEMENT_GUIDE.md": "_maintenance/project-documentation/rental-business-analytics/REFINEMENT_GUIDE.md",
    "README-INSTALL-GA4.txt": "_maintenance/project-documentation/analytics/GA4-implementation.md",
}

ROOT_README = r'''# Suyash Yadav — Data Analytics Portfolio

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
'''

MAINTENANCE_README = r'''# Portfolio maintenance area

This folder contains development tools and supporting documentation, not website runtime files.

- `resume-publisher/`: active Windows one-click resume publisher.
- `chart-sources/rental-business-analytics/`: reproducible rental case-study chart generator.
- `chart-sources/advertising-performance/`: reproducible advertising chart generator.
- `project-documentation/rental-business-analytics/`: chart provenance and visual refinement notes.
- `project-documentation/analytics/`: GA4 implementation notes.
- `repository-audit/`: read-only inventory/audit tool and the one-time cleanup utility.

Keep these scripts here. The live site continues to load its HTML pages and runtime files from the repository root and `assets/`.
'''

RESUME_README = r'''# One-click resume publisher

## The only resume file

`assets/docs/SuyashYadav_DA.pdf`

## Every future update

1. Open `assets/docs/`.
2. Delete the previous `SuyashYadav_DA.pdf` if needed.
3. Copy the new resume into `assets/docs/` and name it exactly `SuyashYadav_DA.pdf`.
4. Double-click `publish_resume.bat` in the repository root.

The batch launcher runs this Python publisher. It reads the fixed PDF path automatically; there is no file picker. It verifies the PDF header, preserves the replacement while synchronizing `main`, stages only the canonical PDF, creates a commit and pushes to `origin/main`.

The publisher refuses to continue when other tracked files have uncommitted changes. It uses the existing Git authentication and does not store a GitHub token. Direct pushes to `main` must be permitted. If GitHub rejects a push, the resume commit remains local and needs a pull request.

The homepage links and cache-busting logic already point to this stable filename. Routine resume updates never modify HTML or JavaScript.
'''

RESUME_PUBLISHER = r'''from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_repository_root() -> Path:
    script = Path(__file__).resolve()
    for candidate in script.parents:
        if (candidate / "index.html").is_file() and (candidate / "assets").is_dir() and (candidate / ".git").exists():
            return candidate
    raise RuntimeError("Could not locate the portfolio repository root above the publisher script.")


ROOT = find_repository_root()
DEST = ROOT / "assets" / "docs" / "SuyashYadav_DA.pdf"
REL_DEST = "assets/docs/SuyashYadav_DA.pdf"


def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, encoding="utf-8", errors="replace"
    )
    if result.stdout.strip():
        print(result.stdout.rstrip())
    if check and result.returncode != 0:
        raise RuntimeError(f"Git command failed: git {' '.join(args)}")
    return result


def status_paths() -> set[str]:
    result = run_git("status", "--porcelain", "--untracked-files=no")
    paths: set[str] = set()
    for line in result.stdout.splitlines():
        if len(line) < 4:
            continue
        entry = line[3:].strip()
        if " -> " in entry:
            entry = entry.split(" -> ", 1)[1]
        paths.add(entry.replace("\\", "/"))
    return paths


def main() -> int:
    print("PORTFOLIO RESUME PUBLISHER\n")
    if not DEST.is_file():
        print(f"ERROR: Expected resume not found: {REL_DEST}")
        print("Place the latest PDF there, keeping that exact filename, then run this tool again.")
        return 1

    replacement_bytes = DEST.read_bytes()
    if not replacement_bytes.startswith(b"%PDF-"):
        print("ERROR: The canonical resume does not have a valid PDF header. Nothing was published.")
        return 1

    branch_result = run_git("branch", "--show-current")
    branch = branch_result.stdout.strip().splitlines()[-1] if branch_result.stdout.strip() else ""
    dirty = status_paths()
    unexpected = dirty - {REL_DEST}
    if unexpected:
        print("\nSTOP: Other tracked files have local changes:")
        for path in sorted(unexpected):
            print(f"  {path}")
        print("Commit or restore those changes separately, then run the publisher again.")
        return 1

    if branch != "main":
        if REL_DEST in dirty:
            run_git("restore", "--source=HEAD", "--staged", "--worktree", "--", REL_DEST)
        print("Switching to main...")
        run_git("switch", "main")

    # The new PDF bytes are already in memory. Restore the tracked version before pulling,
    # then reapply those bytes after main is synchronized with GitHub.
    if REL_DEST in status_paths():
        run_git("restore", "--source=HEAD", "--staged", "--worktree", "--", REL_DEST)

    print("\nSynchronizing main with GitHub...")
    run_git("fetch", "origin")
    run_git("pull", "--ff-only", "origin", "main")

    current_hash = hashlib.sha256(DEST.read_bytes()).hexdigest() if DEST.exists() else None
    replacement_hash = hashlib.sha256(replacement_bytes).hexdigest()
    if current_hash == replacement_hash:
        print("\nThe selected resume is already the published version. No commit is needed.")
        return 0

    with tempfile.NamedTemporaryFile(prefix="resume-", suffix=".pdf", dir=DEST.parent, delete=False) as temp:
        temp.write(replacement_bytes)
        temp_path = Path(temp.name)
    temp_path.replace(DEST)

    run_git("add", "--", REL_DEST)
    staged = run_git("diff", "--cached", "--name-only").stdout.splitlines()
    if staged != [REL_DEST]:
        print("\nSTOP: Safety check failed. The only staged file should be the canonical resume PDF.")
        print("Staged files:")
        print("\n".join(staged) if staged else "(none)")
        return 1

    run_git("commit", "-m", "Update portfolio resume")
    push = run_git("push", "origin", "main", check=False)
    if push.returncode != 0:
        print("\nThe resume commit is saved locally, but GitHub rejected the direct push.")
        print("This may mean main requires pull requests or your account lacks direct-push permission.")
        print("No other files were staged or committed.")
        return 1

    print("\nSUCCESS: Resume published to GitHub on main.")
    print("GitHub Pages will deploy the updated PDF. No HTML edits or PR are needed for routine updates.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FileNotFoundError as exc:
        print(f"ERROR: Required program or file not found: {exc}")
        raise SystemExit(1)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
    except PermissionError as exc:
        print(f"ERROR: Permission denied: {exc}")
        raise SystemExit(1)
'''

RESUME_BAT = r'''@echo off
setlocal
cd /d "%~dp0"
echo.
echo Portfolio Resume Publisher
echo --------------------------
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "_maintenance\resume-publisher\publish_resume.py"
) else (
  python "_maintenance\resume-publisher\publish_resume.py"
)
echo.
pause
'''

MAINTENANCE_FILES = {
    "_maintenance/README.md": MAINTENANCE_README,
    "_maintenance/resume-publisher/README.md": RESUME_README,
    "_maintenance/resume-publisher/publish_resume.py": RESUME_PUBLISHER,
    "_maintenance/repository-audit/organize_portfolio.py": None,
}


def git(*args: str) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=ROOT, text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout.strip() or f"git {' '.join(args)} failed")
    return proc.stdout.strip()


def ensure_preconditions() -> None:
    if not (ROOT / "index.html").is_file() or not (ROOT / "assets").is_dir() or not (ROOT / ".git").exists():
        raise RuntimeError("Run this script from the portfolio repository root (beside index.html and .git).")
    status = git("status", "--porcelain")
    tracked_changes = [line for line in status.splitlines() if not line.startswith("??")]
    if tracked_changes:
        raise RuntimeError(
            "Tracked files already have staged or unstaged changes. Commit or restore those changes first:\n" +
            "\n".join(tracked_changes)
        )
    resume = ROOT / "assets" / "docs" / RESUME_NAME
    if not resume.is_file() or not resume.read_bytes().startswith(b"%PDF-"):
        raise RuntimeError(f"The chosen current resume is missing or invalid: assets/docs/{RESUME_NAME}")
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    expected_old = html.count("assets/docs/Suyash_Yadav_Resume.pdf")
    already_new = html.count(f"assets/docs/{RESUME_NAME}")
    if expected_old != 3 and already_new != 3:
        raise RuntimeError(f"Expected 3 homepage resume links to the old or new fixed path; found old={expected_old}, new={already_new}.")
    js = (ROOT / "assets" / "js" / "main.js").read_text(encoding="utf-8")
    if "AUTO RESUME CACHE BUST START" not in js or "assets/docs/Suyash_Yadav_Resume.pdf" not in js:
        raise RuntimeError("The expected existing resume cache-busting block was not found in assets/js/main.js.")
    for src, dest in MOVE_MAP.items():
        source = ROOT / src
        target = ROOT / dest
        if source.exists() and target.exists():
            raise RuntimeError(f"Move destination already exists; resolve before applying: {dest}")
    for path in ["_maintenance/README.md", "_maintenance/resume-publisher/README.md", "_maintenance/resume-publisher/publish_resume.py"]:
        target = ROOT / path
        if target.exists():
            raise RuntimeError(f"Target already exists; this cleanup appears to have been partially applied: {path}")


def planned_backup_files() -> list[Path]:
    return sorted(
        (p for p in ROOT.rglob("*.bak") if ".git" not in p.parts and p.is_file()),
        key=lambda p: p.relative_to(ROOT).as_posix().lower()
    )


def print_plan() -> None:
    print("PORTFOLIO CLEANUP PLAN (NO CHANGES WILL BE MADE)\n")
    print("Repository:", ROOT)
    print("Keep website pages and runtime assets in their existing locations.")
    print(f"Use assets/docs/{RESUME_NAME} as the one canonical resume file.")
    print("\nMOVE / ORGANISE:")
    for src, dest in MOVE_MAP.items():
        if (ROOT / src).exists():
            print(f"  {src}  ->  {dest}")
    print("  Replace the old root publisher with a fixed-path publisher at _maintenance/resume-publisher/publish_resume.py")
    print("  Write current resume instructions to _maintenance/resume-publisher/README.md")
    print("\nPERMANENTLY DELETE APPROVED OBSOLETE ITEMS:")
    for folder in OBSOLETE_DIRS:
        if (ROOT / folder).exists():
            print(f"  {folder}/")
    for name in OBSOLETE_FILES + OLD_RESUME_FILES + UNUSED_IMAGES:
        if (ROOT / name).is_file():
            print(f"  {name}")
    for path in planned_backup_files():
        print(f"  {path.relative_to(ROOT).as_posix()}")
    print("  scripts/ (only after its build_assets.py has been moved)")
    print("\nUPDATE:")
    print("  index.html: point the 3 resume links to assets/docs/SuyashYadav_DA.pdf")
    print("  assets/js/main.js: cache-bust that same permanent filename")
    print("  README.md: replace obsolete structure and manual Git instructions")
    print("  publish_resume.bat: keep a root-level one-click launcher")
    print("\nPRESERVE:")
    print("  All six website HTML pages, all live CSS/JS, every referenced image, and SuyashYadav_DA.pdf")
    print("  assets/images/02-final-star-schema.png is not in the approved deletion list and will be kept.")
    print("  No files will be staged, committed, pushed, or uploaded by this cleanup tool.")


def apply() -> None:
    ensure_preconditions()
    backup_files = planned_backup_files()

    # Validate exact path substitutions before making any filesystem changes.
    index_path = ROOT / "index.html"
    index_text = index_path.read_text(encoding="utf-8")
    old_href = "assets/docs/Suyash_Yadav_Resume.pdf"
    new_href = f"assets/docs/{RESUME_NAME}"
    if index_text.count(old_href) == 3:
        updated_index = index_text.replace(old_href, new_href)
    elif index_text.count(new_href) == 3:
        updated_index = index_text
    else:
        raise RuntimeError("Homepage resume links changed since the audit. Expected exactly 3 old or 3 new links.")

    js_path = ROOT / "assets" / "js" / "main.js"
    js_text = js_path.read_text(encoding="utf-8")
    old_selector = 'a[href*="Suyash_Yadav_Resume"]'
    new_selector = 'a[href*="SuyashYadav_DA"]'
    old_js_url = "assets/docs/Suyash_Yadav_Resume.pdf"
    new_js_url = f"assets/docs/{RESUME_NAME}"
    if js_text.count(old_selector) != 1 or js_text.count(old_js_url) != 1:
        raise RuntimeError("Unexpected resume cache-busting block in main.js; no changes were made.")
    updated_js = js_text.replace(old_selector, new_selector).replace(old_js_url, new_js_url)

    # All target directories and move paths were checked before this point.
    for src, dest in MOVE_MAP.items():
        source, target = ROOT / src, ROOT / dest
        if source.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))

    # Update moved source scripts so they still resolve the repository root after relocation.
    build_assets = ROOT / MOVE_MAP["scripts/build_assets.py"]
    if build_assets.exists():
        text = build_assets.read_text(encoding="utf-8")
        old = "OUT = Path(__file__).resolve().parents[1] / 'assets' / 'images'"
        new = """def find_portfolio_root():
    for candidate in Path(__file__).resolve().parents:
        if (candidate / 'index.html').is_file() and (candidate / 'assets').is_dir():
            return candidate
    raise RuntimeError('Could not locate portfolio root from chart source script.')

ROOT = find_portfolio_root()
OUT = ROOT / 'assets' / 'images'"""
        if text.count(old) != 1:
            raise RuntimeError("Could not safely update the advertising chart generator output path.")
        build_assets.write_text(text.replace(old, new), encoding="utf-8", newline="")

    rental_source = ROOT / MOVE_MAP["generate_case_study_charts.py"]
    if rental_source.exists():
        text = rental_source.read_text(encoding="utf-8")
        text = text.replace(
            "  python generate_case_study_charts.py \\\n      --data-dir ../rental-business-analytics/Data \\\n      --output-dir ../suyashhh-yadav.github.io/assets/images",
            "  python _maintenance/chart-sources/rental-business-analytics/generate_case_study_charts.py \\\n      --data-dir ../rental-business-analytics/Data \\\n      --output-dir assets/images",
        )
        rental_source.write_text(text, encoding="utf-8", newline="")

    audit_tool = ROOT / MOVE_MAP["portfolio_audit.py"]
    if audit_tool.exists():
        text = audit_tool.read_text(encoding="utf-8")
        old_root = "ROOT = Path.cwd().resolve()"
        new_root = """def find_repository_root() -> Path:
    script_dir = Path(__file__).resolve().parent
    for candidate in (script_dir, *script_dir.parents):
        if (candidate / 'index.html').is_file() and (candidate / '.git').exists():
            return candidate
    return Path.cwd().resolve()


ROOT = find_repository_root()"""
        if text.count(old_root) != 1:
            raise RuntimeError("Could not safely update the repository audit tool's root detection.")
        audit_tool.write_text(text.replace(old_root, new_root), encoding="utf-8", newline="")

    # Install the revised one-click publisher inside the excluded maintenance folder.
    resume_dir = ROOT / "_maintenance" / "resume-publisher"
    resume_dir.mkdir(parents=True, exist_ok=True)
    (resume_dir / "publish_resume.py").write_text(RESUME_PUBLISHER, encoding="utf-8", newline="")
    (resume_dir / "README.md").write_text(RESUME_README, encoding="utf-8", newline="")
    (ROOT / "_maintenance" / "README.md").write_text(MAINTENANCE_README, encoding="utf-8", newline="")
    (ROOT / "publish_resume.bat").write_text(RESUME_BAT, encoding="utf-8", newline="")

    # The website and cache-busting code use the single DA resume file from now on.
    index_path.write_text(updated_index, encoding="utf-8", newline="")
    js_path.write_text(updated_js, encoding="utf-8", newline="")

    # Delete explicitly approved obsolete packages, one-time scripts and old docs.
    for folder in OBSOLETE_DIRS:
        target = ROOT / folder
        if target.exists():
            shutil.rmtree(target)
    for name in OBSOLETE_FILES + OLD_RESUME_FILES + UNUSED_IMAGES:
        target = ROOT / name
        if target.is_file():
            target.unlink()
    for path in backup_files:
        if path.exists():
            path.unlink()

    # Remove the now-empty old chart-scripts folder.
    scripts_dir = ROOT / "scripts"
    if scripts_dir.exists() and scripts_dir.is_dir() and not any(scripts_dir.iterdir()):
        scripts_dir.rmdir()

    # Replace the inaccurate root handbook with a concise, current one.
    (ROOT / "README.md").write_text(ROOT_README, encoding="utf-8", newline="")

    # Keep a copy of this cleanup utility in the maintenance audit folder.
    script_copy = ROOT / "_maintenance" / "repository-audit" / "organize_portfolio.py"
    script_copy.parent.mkdir(parents=True, exist_ok=True)
    if Path(__file__).resolve() != script_copy.resolve():
        shutil.copy2(Path(__file__).resolve(), script_copy)

    print("\nCLEANUP APPLIED.")
    print("No Git staging, commit or push was performed.")
    print("The next step is local verification, then a feature-branch PR.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Organize the portfolio repo and remove approved obsolete files.")
    parser.add_argument("--plan", action="store_true", help="Print the planned changes without modifying files (default).")
    parser.add_argument("--apply", action="store_true", help="Apply the cleanup after preflight and explicit confirmation.")
    args = parser.parse_args()

    if args.apply and args.plan:
        parser.error("Choose either --plan or --apply, not both.")
    try:
        ensure_preconditions()
        print_plan()
        if not args.apply:
            print("\nDRY RUN ONLY. To apply the approved cleanup, run: python organize_portfolio.py --apply")
            return 0
        print("\nThis permanently deletes the obsolete files listed above from the working tree.")
        answer = input("Type CLEANUP to proceed: ").strip()
        if answer != "CLEANUP":
            print("Cancelled. No cleanup actions were run.")
            return 0
        apply()
        return 0
    except (OSError, RuntimeError) as exc:
        print(f"\nERROR: {exc}")
        print("No Git staging, commit or push was performed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
