"""Self-pin: move the kit's own pins to a release tag.

The self-pin workflow runs this script on every tag push, with the tag as its
one argument. It reads the pins and refuses; for a newer release tag it moves
each pin on a new branch, opens the self-pin PR, turns on auto-merge for that
PR alone and closes an older self-pin PR. It then watches `test` and
`contracts` on that PR for 25 minutes, files a needs-ruling issue when one does
not pass, and waits up to 5 minutes for the merge when both pass.

The App's one-time setup, made by the user: a GitHub App with no webhook,
installed on JJandDjango/sdlc-kit alone, with Contents, Workflows and
Pull requests read and write and Metadata read. Its id goes in the repo
variable SELF_PIN_APP_ID and its private key in the repo secret
SELF_PIN_APP_KEY.
"""

import json
import os
import re
import subprocess
import sys
import time

PINNED_FILES = (
    ".github/workflows/sdlc.yml",
    "docs/usage/restricted-environments.md",
)
CHECKS = ("test", "contracts")
RELEASE_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
SELF_PIN_HEAD = re.compile(r"self-pin/(v[0-9]+\.[0-9]+\.[0-9]+)")
THEORY = (
    "a release tag is the user's word for its self-pin, so the kit's own CI and "
    "usage page take the tag every consumer pins to."
)


def run(argv):
    return subprocess.run(
        argv, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )


def sleep(seconds):
    time.sleep(seconds)


def clock():
    return time.monotonic()


def is_release_tag(tag):
    if not RELEASE_TAG.fullmatch(tag):
        return False
    kind = run(["git", "cat-file", "-t", tag])
    if kind.returncode != 0 or kind.stdout.strip() != "tag":
        return False
    return (
        run(["git", "merge-base", "--is-ancestor", tag, "origin/main"]).returncode == 0
    )


def find_pins(text, repo):
    pattern = re.compile(
        re.escape(f"git+https://github.com/{repo}.git@v")
        + r"([0-9]+)\.([0-9]+)\.([0-9]+)(?![0-9A-Za-z_+\-]|\.[0-9])"
    )
    return [tuple(int(n) for n in m.groups()) for m in pattern.finditer(text)]


def name(version):
    return "v{}.{}.{}".format(*version)


def failed(label, result):
    last = (result.stderr.strip().splitlines() or [""])[-1]
    print(
        f"Self-pin: {label} failed (exit {result.returncode}): {last}", file=sys.stderr
    )
    return 1


def run_url(repo):
    return "{}/{}/actions/runs/{}".format(
        os.environ.get("GITHUB_SERVER_URL", ""),
        repo,
        os.environ.get("GITHUB_RUN_ID", ""),
    )


def move_pins(path, repo, version):
    pattern = re.compile(
        re.escape(f"git+https://github.com/{repo}.git@").encode()
        + rb"v([0-9]+)\.([0-9]+)\.([0-9]+)(?![0-9A-Za-z_+\-]|\.[0-9])"
    )

    def move(match):
        if tuple(int(n) for n in match.groups()) >= version:
            return match.group(0)
        return (
            match.group(0)[: match.start(1) - match.start(0) - 1]
            + name(version).encode()
        )

    with open(path, "rb") as f:
        old = f.read()
    new = pattern.sub(move, old)
    if new == old:
        return False
    with open(path, "wb") as f:
        f.write(new)
    return True


def open_pr(tag, version, newest, repo, bot, listed, as_app):
    sha = run(["git", "rev-list", "-n", "1", tag])
    if sha.returncode != 0:
        return failed("git rev-list", sha)
    branch = f"self-pin/{tag}"
    made = run(["git", "checkout", "-b", branch, "origin/main"])
    if made.returncode != 0:
        return failed("git checkout", made)
    for path in PINNED_FILES:
        if move_pins(path, repo, version):
            added = run(["git", "add", "--", path])
            if added.returncode != 0:
                return failed("git add", added)
    url = run_url(repo)
    title = f"Self-pin: the kit's own workflow and usage page take the {tag} tag"
    first = f"The {tag} tag points at {sha.stdout.strip()[:12]}. This PR moves each pin from {name(newest)} to {tag}:"
    message = f"{title}\n\n{first}\n\nContract: self-pin\nTheory: {THEORY}"
    committed = run(
        [
            "git",
            "-c",
            f"user.name={bot}",
            "-c",
            f"user.email={bot}@users.noreply.github.com",
            "commit",
            "-m",
            message,
        ]
    )
    if committed.returncode != 0:
        return failed("git commit", committed)
    pushed = run(["git", "push", "origin", branch])
    if pushed.returncode != 0:
        return failed("git push", pushed)
    body = "\n".join(
        [first]
        + [f"- {path}" for path in PINNED_FILES]
        + [
            f"Opened by the self-pin workflow: {url}. Auto-merge is on; test and contracts gate it."
        ]
    )
    opened = as_app(
        [
            "gh",
            "pr",
            "create",
            "--base",
            "main",
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body,
        ]
    )
    found = re.search(r"/pull/([0-9]+)", opened.stdout)
    if opened.returncode != 0 or not found:
        return failed("gh pr create", opened)
    number = int(found.group(1))
    merging = as_app(["gh", "pr", "merge", str(number), "--auto", "--merge"])
    if merging.returncode != 0:
        return failed("gh pr merge", merging)
    print(
        f"Self-pin: PR #{number} opened for {tag} ({name(newest)} to {tag}); auto-merge on."
    )
    ended = close_older(tag, version, number, listed, as_app)
    if ended:
        return ended
    return watch(tag, number, repo)


def close_older(tag, version, number, listed, as_app):
    for pr in listed:
        older = SELF_PIN_HEAD.fullmatch(pr["headRefName"])
        if not older or tuple(int(n) for n in older.group(1)[1:].split(".")) >= version:
            continue
        closing = as_app(
            [
                "gh",
                "pr",
                "close",
                str(pr["number"]),
                "--comment",
                f"Superseded by #{number} ({tag}).",
                "--delete-branch",
            ]
        )
        if closing.returncode != 0:
            return failed("gh pr close", closing)
        print(f"Self-pin: PR #{pr['number']} closed; superseded by #{number}.")
    return 0


def read_checks(number):
    """The result of each check: True passed, False failed, None no result yet; or the failed gh call."""
    answer = run(
        ["gh", "pr", "checks", str(number), "--required", "--json", "name,bucket"]
    )
    if (
        answer.returncode == 1
        and not answer.stdout.strip()
        and re.search(
            r"no (required )?checks reported on the '.*' branch", answer.stderr
        )
    ):
        return {}, None
    if answer.returncode != 0:
        return None, failed("gh pr checks", answer)
    buckets = {
        entry["name"]: entry["bucket"] for entry in json.loads(answer.stdout or "[]")
    }
    results = {}
    for check in CHECKS:
        bucket = buckets.get(check)
        if bucket in ("pass", "skipping"):
            results[check] = True
        elif bucket in ("fail", "cancel"):
            results[check] = False
    return results, None


def wait(seconds, read):
    """Read, then sleep 30 s and read again until read answers or the window ends; the last answer."""
    start = clock()
    slept = 0
    while True:
        answer = read()
        if answer is not None or slept * 30 >= seconds or clock() - start >= seconds:
            return answer
        sleep(30)
        slept += 1


def watch(tag, number, repo):
    outcome = {}

    def read():
        results, stopped = read_checks(number)
        outcome["stopped"] = stopped
        outcome["results"] = results
        return True if stopped is not None or len(results) == len(CHECKS) else None

    wait(25 * 60, read)
    if outcome["stopped"] is not None:
        return outcome["stopped"]
    results = outcome["results"]
    bad = [check for check in CHECKS if results.get(check) is not True]
    if bad:
        title = f"Self-pin {tag}: {' and '.join(bad)} failed on PR #{number}"
        body = f"PR #{number} stays open and unmerged. Run: {run_url(repo)}."
        filed = run(
            [
                "gh",
                "issue",
                "create",
                "--label",
                "needs-ruling",
                "--title",
                title,
                "--body",
                body,
            ]
        )
        if filed.returncode != 0:
            return failed("gh issue create", filed)
        print(title)
        return 0
    print(f"Self-pin: test and contracts passed on PR #{number}.")
    merged = {}

    def read_state():
        viewed = run(["gh", "pr", "view", str(number), "--json", "state"])
        if viewed.returncode != 0:
            merged["stopped"] = failed("gh pr view", viewed)
            return True
        try:
            return True if json.loads(viewed.stdout).get("state") == "MERGED" else None
        except (ValueError, AttributeError):
            return None

    if wait(5 * 60, read_state) is not True:
        print(
            f"Self-pin: PR #{number} passed its checks but did not merge in 5 minutes.",
            file=sys.stderr,
        )
        return 1
    if "stopped" in merged:
        return merged["stopped"]
    print(f"Self-pin: PR #{number} merged.")
    return 0


def main(argv):
    tag = argv[0]
    repo = os.environ.get("GITHUB_REPOSITORY", "JJandDjango/sdlc-kit")
    if not is_release_tag(tag):
        print(f"Self-pin: {tag} is not a release tag; no PR opened.")
        return 0
    version = tuple(int(n) for n in tag[1:].split("."))

    pins = {}
    for path in PINNED_FILES:
        shown = run(["git", "show", f"origin/main:{path}"])
        if shown.returncode != 0:
            return failed("git show", shown)
        pins[path] = find_pins(shown.stdout, repo)

    bare = [path for path in PINNED_FILES if not pins[path]]
    if bare:
        url = run_url(repo)
        for path in bare:
            title = f"Self-pin {tag}: {path} holds no pin; no PR opened."
            body = f"No line in the file installs the kit from its git URL at a tag. Run: {url}."
            filed = run(
                [
                    "gh",
                    "issue",
                    "create",
                    "--label",
                    "needs-ruling",
                    "--title",
                    title,
                    "--body",
                    body,
                ]
            )
            if filed.returncode != 0:
                return failed("gh issue create", filed)
            print(title)
        return 0

    every = [pin for path in PINNED_FILES for pin in pins[path]]
    if all(pin == version for pin in every):
        print(f"Self-pin: every pin already reads {tag}; no PR opened.")
        return 0
    newest = max(every)
    if version <= newest:
        print(
            f"Self-pin: {tag} is not newer than the pinned {name(newest)}; no PR opened."
        )
        return 0

    run_token = os.environ.get("GH_TOKEN")

    def as_app(argv):
        os.environ["GH_TOKEN"] = os.environ.get("SELF_PIN_TOKEN", "")
        try:
            return run(argv)
        finally:
            if run_token is None:
                os.environ.pop("GH_TOKEN", None)
            else:
                os.environ["GH_TOKEN"] = run_token

    listing = run(
        [
            "gh",
            "pr",
            "list",
            "--state",
            "open",
            "--json",
            "number,headRefName,isCrossRepository",
        ]
    )
    if listing.returncode != 0:
        return failed("gh pr list", listing)
    # Anyone can name a fork's branch self-pin/{tag}: only this repository's own PRs count.
    listed = [
        pr
        for pr in json.loads(listing.stdout or "[]")
        if pr.get("isCrossRepository") is False
    ]
    for pr in listed:
        if pr["headRefName"] == f"self-pin/{tag}":
            merging = as_app(
                ["gh", "pr", "merge", str(pr["number"]), "--auto", "--merge"]
            )
            if merging.returncode != 0:
                return failed("gh pr merge", merging)
            print(f"Self-pin: PR #{pr['number']} is open for {tag}; watching it again.")
            ended = close_older(tag, version, pr["number"], listed, as_app)
            if ended:
                return ended
            return watch(tag, pr["number"], repo)
    bot = os.environ.get("SELF_PIN_BOT", "sdlc-self-pin[bot]")
    return open_pr(tag, version, newest, repo, bot, listed, as_app)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
