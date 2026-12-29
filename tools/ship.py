"""N248 (A4): versions at merge only. Run on a row's branch (pushed, clean) when the row is ready; only this writes VERSION and the
version lines, so two sessions never make the same version (two V4.59s were made).

python3 tools/ship.py "one line, in the client's words" [--pr N] [--version 5.00] [--dry-run] [--no-merge]

1. Merge origin/main into the branch (a conflict only in the version lines takes main's; any other stops: fix it, commit, run again).
2. The next free version: main's VERSION + 0.01 (4.62 → 4.63).
3. VERSION and one HISTORY line (N375: nothing else, so no other doc's line clashes between branches).
4. checks.py --quick and privacy_check.py; stops if either fails.
5. One commit "V4.63: words", pushed; then the branch's PR (--pr, or the open PR for this branch) marked ready and merged through
   `gh api` (REST: cloud sessions refuse `gh pr`). If main moved meanwhile, it starts again (up to 3 times). Without gh it prints
   what's left to do.
PR titles and branch names name the row (N248), never a version."""
import datetime, pathlib, re, shutil, subprocess, sys

from claim import repo_slug

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINES = {"VERSION", "docs/HISTORY.md"}   # what only ship.py writes


def run(*a, check=True):
    r = subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"stopped: {' '.join(a[:3])} … exited {r.returncode}\n{(r.stdout + r.stderr)[-800:]}")
    return r


def git(*a, check=True):
    return run("git", *a, check=check).stdout.strip()


FROM = "7.00"   # 29 Dec 2026, the client: "Make the next version start at v7" (main below it takes this next; 6.100 sorts by number, not as 6.1)


def next_version(main_v):
    major, minor = (main_v.strip().split(".") + ["0"])[:2]
    if (int(major), int(minor)) < tuple(int(x) for x in FROM.split(".")): return FROM
    return f"{major}.{int(minor) + 1:0{len(minor)}d}"


def label(v):
    return "V" + re.sub(r"\.0+$", "", v)   # 5.00 → V5 (the next is 5.01)


def write_lines(v, words):
    when = datetime.date.today().strftime("%-d %b %Y")
    lab = label(v)
    (ROOT / "VERSION").write_text(v + "\n")
    hist = ROOT / "docs/HISTORY.md"
    hist.write_text(hist.read_text().rstrip() + f"\n- **{lab}** ({when}): {words}\n")
    return lab


def merge_pr(pr, branch):
    """N375: the PR marked ready and merged with REST calls only (`gh pr` needs GraphQL, which cloud sessions refuse). None when merged."""
    slug = repo_slug()
    if not slug:
        return "no GitHub remote"
    if not pr:
        owner = slug.split("/")[0]
        pr = run("gh", "api", f"repos/{slug}/pulls?head={owner}:{branch}&state=open", "--jq", ".[0].number", check=False).stdout.strip()
        if not pr or pr == "null":
            return f"no open PR for {branch}"
    for ready in (["gh", "pr", "ready", pr], ["gh", "api", "-X", "POST", f"repos/{slug}/pulls/{pr}/ccr/ready_for_review"]):
        if run("gh", "api", f"repos/{slug}/pulls/{pr}", "--jq", ".draft", check=False).stdout.strip() != "true":
            break
        run(*ready, check=False)
    r = run("gh", "api", "-X", "PUT", f"repos/{slug}/pulls/{pr}/merge", "-f", "merge_method=merge", check=False)
    return None if r.returncode == 0 else (r.stdout + r.stderr).strip()


def main(argv):
    ver = argv[argv.index("--version") + 1] if "--version" in argv else None   # 2 Dec 2026, the client: "call this v5": a named version (--version 5.00 → V5)
    pr = argv[argv.index("--pr") + 1] if "--pr" in argv else None
    words = next((a for a in argv if not a.startswith("--") and a not in (pr, ver)), None)
    if not words:
        print(__doc__); return 2
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "HEAD"):
        print("run it on the row's branch, not main"); return 1
    if git("status", "--porcelain", "--untracked-files=no"):
        print("commit (and push) your changes first"); return 1
    for _ in range(3):
        git("fetch", "-q", "origin", "main")
        main_sha = git("rev-parse", "origin/main")
        if "--dry-run" in argv:
            print(f"would ship {label(next_version(git('show', 'origin/main:VERSION')))} from {branch}: {words}"); return 0
        if run("git", "merge", "--no-edit", "origin/main", check=False).returncode:
            clash = set(git("diff", "--name-only", "--diff-filter=U").split())
            if not clash or not clash <= LINES:                    # a real conflict in the row's own files
                print("merging main hit a conflict: fix it, commit, run ship.py again"); return 1
            git("checkout", "--theirs", *clash); git("add", *clash)   # only the version lines: main's win, this branch takes the next
            git("commit", "-qm", "Merge main (its version lines kept; this branch takes the next)")
        v = ver or next_version(git("show", "origin/main:VERSION"))
        lab = write_lines(v, words)
        for args in ([sys.executable, "tools/checks.py", "--quick"], [sys.executable, "house/privacy_check.py"]):
            r = run(*args, check=False)
            print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
            if r.returncode:
                run("git", "checkout", "--", ".")
                print("stopped: fix what failed (the version lines were put back)"); return 1
        git("fetch", "-q", "origin", "main")
        if git("rev-parse", "origin/main") != main_sha:            # another merge landed during the checks: take the next number
            run("git", "checkout", "--", ".")
            print("main moved meanwhile: again"); continue
        git("commit", "-qam", f"{lab}: {words}")
        git("push", "-q", "-u", "origin", branch)
        if "--no-merge" in argv or not shutil.which("gh"):
            print(f"{lab} pushed on {branch}: merge its PR now" + ("" if shutil.which("gh") else " (no gh here)")); return 0
        err = merge_pr(pr, branch)
        if err:
            print(f"{lab} pushed on {branch}, but gh couldn't merge: {err[:200]} (main moved? run ship.py again)"); return 1
        print(f"{lab} merged from {branch}"); return 0
    print("main kept moving: try again"); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
