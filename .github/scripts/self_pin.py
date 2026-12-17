"""Self-pin: move the kit's own pins to a release tag.

The self-pin workflow runs this script on every tag push, with the tag as its
one argument. This unit reads the pins and refuses; the PR, the watch and the
App's one-time setup come with the later units.
"""
import os
import re
import subprocess
import sys

PINNED_FILES = (
    ".github/workflows/sdlc.yml",
    "docs/usage/restricted-environments.md",
)
RELEASE_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")


def run(argv):
    return subprocess.run(
        argv, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )


def is_release_tag(tag):
    if not RELEASE_TAG.fullmatch(tag):
        return False
    kind = run(["git", "cat-file", "-t", tag])
    if kind.returncode != 0 or kind.stdout.strip() != "tag":
        return False
    return run(["git", "merge-base", "--is-ancestor", tag, "origin/main"]).returncode == 0


def find_pins(text, repo):
    pattern = re.compile(
        re.escape(f"git+https://github.com/{repo}.git@v")
        + r"([0-9]+)\.([0-9]+)\.([0-9]+)(?![0-9A-Za-z_+\-]|\.[0-9])"
    )
    return [tuple(int(n) for n in m.groups()) for m in pattern.finditer(text)]


def name(version):
    return "v{}.{}.{}".format(*version)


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
            last = (shown.stderr.strip().splitlines() or [""])[-1]
            print(f"Self-pin: git show failed (exit {shown.returncode}): {last}", file=sys.stderr)
            return 1
        pins[path] = find_pins(shown.stdout, repo)

    bare = [path for path in PINNED_FILES if not pins[path]]
    if bare:
        url = "{}/{}/actions/runs/{}".format(
            os.environ.get("GITHUB_SERVER_URL", ""),
            repo,
            os.environ.get("GITHUB_RUN_ID", ""),
        )
        for path in bare:
            title = f"Self-pin {tag}: {path} holds no pin; no PR opened."
            body = f"No line in the file installs the kit from its git URL at a tag. Run: {url}."
            filed = run(["gh", "issue", "create", "--label", "needs-ruling", "--title", title, "--body", body])
            if filed.returncode != 0:
                last = (filed.stderr.strip().splitlines() or [""])[-1]
                print(f"Self-pin: gh issue create failed (exit {filed.returncode}): {last}", file=sys.stderr)
                return 1
            print(title)
        return 0

    every = [pin for path in PINNED_FILES for pin in pins[path]]
    if all(pin == version for pin in every):
        print(f"Self-pin: every pin already reads {tag}; no PR opened.")
        return 0
    newest = max(every)
    if version <= newest:
        print(f"Self-pin: {tag} is not newer than the pinned {name(newest)}; no PR opened.")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
