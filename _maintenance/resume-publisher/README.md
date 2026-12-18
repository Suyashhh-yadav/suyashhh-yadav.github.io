# One-click resume publisher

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
