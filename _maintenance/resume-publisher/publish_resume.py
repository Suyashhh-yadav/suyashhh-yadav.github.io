from __future__ import annotations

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
