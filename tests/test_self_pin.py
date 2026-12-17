"""Tests of the self-pin script, units sp1-read-pins and sp2-open-pr (contract `self-pin`).

The script, `.github/scripts/self_pin.py`, is loaded by path (as `test_herdr_start.py` loads
`loop.py`). Every git and gh call goes through its one `run(argv)` seam, which these tests
replace with a fake repo: no network, no real git. sp1 covers the read and the refusals:
SC4.1 (not a release tag), SC4.2 and SC4.3 (not newer, already pinned), SC3.3 (a pinned file
that holds no pin). sp2, whose helpers start with `open_`, covers the PR: the branch, the pin
edit, the commit, the push, the PR, auto-merge, the close of an older self-pin PR, the failed
calls of that path and the split of the two tokens (SC1.1, SC1.2, SC1.3, SC2.3); its tests run
in a temp directory that stands for the checkout. A later unit adds the watch and the workflow
file.
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_REL = ".github/scripts/self_pin.py"
SCRIPT = ROOT / SCRIPT_REL

REPO = "JJandDjango/sdlc-kit"
SERVER = "https://github.com"
RUN_ID = "4242"
RUN_URL = f"{SERVER}/{REPO}/actions/runs/{RUN_ID}"

SDLC_YML = ".github/workflows/sdlc.yml"
USAGE_MD = "docs/usage/restricted-environments.md"

# git subcommands the read may use; any other git call is a write.
READ_GIT = {"cat-file", "merge-base", "show", "rev-list", "rev-parse"}


@pytest.fixture(autouse=True)
def own_folder(monkeypatch, tmp_path):
    """Run every test in a temp folder: for a newer tag the script edits the pinned files of
    the current directory, which must never be this repository's own."""
    monkeypatch.chdir(tmp_path)


def sdlc_text(tag, repo=REPO):
    return (
        "jobs:\n  contracts:\n    steps:\n      - name: Install the kit\n"
        f'        run: pip install "git+https://github.com/{repo}.git@{tag}"\n'
        "      - run: python -m taskcontract validate\n"
    )


def usage_text(tag, repo=REPO):
    return (
        "# Restricted environments\n\nRun the check with uv:\n\n```\n"
        f'uv run --no-project --with "sdlc-taskcontract @ git+https://github.com/{repo}.git@{tag}" '
        "python -m taskcontract validate specs/<task-id>/contract.yaml --profile ready\n```\n"
    )


def pins(sdlc_tag, usage_tag, repo=REPO):
    return {SDLC_YML: sdlc_text(sdlc_tag, repo), USAGE_MD: usage_text(usage_tag, repo)}


class FakeRepo:
    """The fake `run`: answers git reads from a table, records every call."""

    def __init__(self, tag, files, kind="tag", on_main=True, broken=()):
        self.tag = tag
        self.files = files
        self.kind = kind
        self.on_main = on_main
        self.broken = set(broken)  # paths whose `git show` fails, as a git that could not read
        self.calls = []

    def __call__(self, argv):
        assert isinstance(argv, list) and all(isinstance(a, str) for a in argv), argv
        self.calls.append(list(argv))
        return self.answer(list(argv))

    def done(self, argv, rc=0, out="", err=""):
        return subprocess.CompletedProcess(argv, rc, stdout=out, stderr=err)

    def answer(self, argv):
        if argv[:3] == ["git", "cat-file", "-t"]:
            if argv[3] == self.tag:
                return self.done(argv, 0, self.kind + "\n")
            return self.done(argv, 128, "", "fatal: not a valid object name\n")
        if argv[:3] == ["git", "merge-base", "--is-ancestor"]:
            return self.done(argv, 0 if self.on_main else 1)
        if argv[:2] == ["git", "show"] and argv[2].startswith("origin/main:"):
            path = argv[2][len("origin/main:"):]
            if path in self.broken:
                return self.done(argv, 128, "", "fatal: unable to read the tree of 'origin/main'\n")
            if path in self.files:
                return self.done(argv, 0, self.files[path])
            return self.done(argv, 128, "", f"fatal: path '{path}' does not exist in 'origin/main'\n")
        if argv[:4] == ["git", "rev-list", "-n", "1"]:
            return self.done(argv, 0, "1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b\n")
        if argv[:3] == ["gh", "issue", "create"]:
            return self.done(argv, 0, f"{SERVER}/{REPO}/issues/301\n")
        if argv[:3] == ["gh", "pr", "list"]:
            return self.done(argv, 0, "[]\n")
        return self.done(argv)

    def issues(self):
        return [c for c in self.calls if c[:3] == ["gh", "issue", "create"]]


def load():
    assert SCRIPT.is_file(), f"{SCRIPT_REL} is missing"
    spec = importlib.util.spec_from_file_location("self_pin_under_test_sp1", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def go(monkeypatch, capsys, tag, files=None, *, kind="tag", on_main=True, repo=REPO,
       tokens=True, swallow=False, broken=()):
    """Run `main([tag])` against a fake repo. Returns (exit code, stdout lines, fake)."""
    mod = load()
    fake = FakeRepo(tag, files if files is not None else {}, kind=kind, on_main=on_main,
                    broken=broken)
    monkeypatch.setattr(mod, "run", fake)
    monkeypatch.setenv("GITHUB_REPOSITORY", repo)
    monkeypatch.setenv("GITHUB_SERVER_URL", SERVER)
    monkeypatch.setenv("GITHUB_RUN_ID", RUN_ID)
    monkeypatch.delenv("GITHUB_REF_NAME", raising=False)
    if tokens:
        monkeypatch.setenv("GH_TOKEN", "run-token")
        monkeypatch.setenv("SELF_PIN_TOKEN", "app-token")
    else:
        monkeypatch.delenv("GH_TOKEN", raising=False)
        monkeypatch.delenv("SELF_PIN_TOKEN", raising=False)
        monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    code = None
    try:
        code = mod.main([tag])
    except (Exception, SystemExit):
        # A later unit goes on past the read, on this fake's bare answers; a failed git
        # call may end the run with an error. The tests that swallow pin only what the
        # read printed and filed, never the exit code.
        if not swallow:
            raise
    out = capsys.readouterr().out
    return code, out.splitlines(), fake


def assert_reads_only(fake, issues_ok=False):
    """No PR, no branch, no push; an issue only where `issues_ok`."""
    for argv in fake.calls:
        if argv[0] == "git":
            assert argv[1] in READ_GIT, f"a git write or unknown call: {argv}"
        else:
            assert argv[0] == "gh" and issues_ok and argv[1:3] == ["issue", "create"], (
                f"a gh call a refusal may not make: {argv}"
            )


def option(argv, name):
    assert name in argv, f"{name} missing from {argv}"
    return argv[argv.index(name) + 1]


# SC4.1: a tag that is not a release tag ------------------------------------------------

NOT_RELEASE_NAMES = [
    "v0.25.1-rc1",
    "nightly",
    "v1.2",
    "0.25.1",
    "v1.2.3.4",
    "v0.25.1+build5",
    "vv0.25.1",
    "v0.25.x",
    "V0.25.1",
]


@pytest.mark.parametrize("tag", NOT_RELEASE_NAMES)
def test_sc4_1_name_not_of_release_form_shows_its_line_and_opens_nothing(monkeypatch, capsys, tag):
    # annotated and on main, so the name alone refuses; no tokens, so the line precedes both
    code, out, fake = go(monkeypatch, capsys, tag, pins("v0.25.0", "v0.25.0"), tokens=False)
    assert out == [f"Self-pin: {tag} is not a release tag; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


def test_sc4_1_lightweight_tag_is_not_a_release_tag(monkeypatch, capsys):
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", pins("v0.25.0", "v0.25.0"), kind="commit")
    assert ["git", "cat-file", "-t", "v0.25.1"] in fake.calls
    assert out == ["Self-pin: v0.25.1 is not a release tag; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


def test_sc4_1_tag_not_on_main_is_not_a_release_tag(monkeypatch, capsys):
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", pins("v0.25.0", "v0.25.0"), on_main=False)
    assert ["git", "merge-base", "--is-ancestor", "v0.25.1", "origin/main"] in fake.calls
    assert out == ["Self-pin: v0.25.1 is not a release tag; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


@pytest.mark.parametrize("variant", ["bad-name", "lightweight", "off-main"])
def test_sc4_1_refusal_comes_before_the_pin_read(monkeypatch, capsys, variant):
    # files with no pin at all: a script that read the pins first would file SC3.3's issue
    empty = {SDLC_YML: "name: sdlc\n", USAGE_MD: "# page\n"}
    tag = "v0.25.1-rc1" if variant == "bad-name" else "v0.25.1"
    code, out, fake = go(
        monkeypatch, capsys, tag, empty,
        kind="commit" if variant == "lightweight" else "tag",
        on_main=variant != "off-main",
    )
    assert out == [f"Self-pin: {tag} is not a release tag; no PR opened."]
    assert code == 0
    assert fake.issues() == []
    assert_reads_only(fake)


def test_sc4_1_run_as_a_program_prints_the_line_on_stdout_and_exits_0(tmp_path):
    assert SCRIPT.is_file(), f"{SCRIPT_REL} is missing"
    env = {k: v for k, v in os.environ.items()
           if k not in ("GH_TOKEN", "GITHUB_TOKEN", "SELF_PIN_TOKEN", "GITHUB_REF_NAME")}
    env["GITHUB_REPOSITORY"] = REPO
    proc = subprocess.run(
        [sys.executable, "-P", str(SCRIPT), "nightly"],
        cwd=tmp_path, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=60,
    )
    assert proc.stdout.splitlines() == ["Self-pin: nightly is not a release tag; no PR opened."]
    assert proc.returncode == 0


# The read: the pin in each pinned file -------------------------------------------------

def test_sp1_reads_each_pinned_file_on_origin_main(monkeypatch, capsys):
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", pins("v0.25.1", "v0.25.1"))
    assert ["git", "cat-file", "-t", "v0.25.1"] in fake.calls
    assert ["git", "merge-base", "--is-ancestor", "v0.25.1", "origin/main"] in fake.calls
    assert ["git", "show", f"origin/main:{SDLC_YML}"] in fake.calls
    assert ["git", "show", f"origin/main:{USAGE_MD}"] in fake.calls
    assert out == ["Self-pin: every pin already reads v0.25.1; no PR opened."]
    assert code == 0


def test_sp1_the_repo_in_the_pin_is_github_repository(monkeypatch, capsys):
    other = "acme/widget-kit"
    code, out, fake = go(monkeypatch, capsys, "v1.0.0", pins("v1.0.0", "v1.0.0", repo=other), repo=other)
    assert out == ["Self-pin: every pin already reads v1.0.0; no PR opened."]
    assert code == 0
    assert fake.issues() == []


# SC4.2: a release tag not newer than the pinned tag ------------------------------------

@pytest.mark.parametrize("tag,pin", [
    ("v0.24.3", "v0.25.0"),
    ("v0.9.0", "v0.10.0"),
    ("v0.25.1", "v0.25.2"),
    ("v0.99.99", "v1.0.0"),
    ("v2.0.0", "v10.0.0"),
])
def test_sc4_2_release_tag_not_newer_than_the_pin_shows_its_line(monkeypatch, capsys, tag, pin):
    code, out, fake = go(monkeypatch, capsys, tag, pins(pin, pin))
    assert out == [f"Self-pin: {tag} is not newer than the pinned {pin}; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


@pytest.mark.parametrize("sdlc_tag,usage_tag", [("v0.25.0", "v0.24.0"), ("v0.24.0", "v0.25.0")])
def test_sc4_2_pins_that_disagree_the_newest_is_the_pinned_tag(monkeypatch, capsys, sdlc_tag, usage_tag):
    code, out, fake = go(monkeypatch, capsys, "v0.24.5", pins(sdlc_tag, usage_tag))
    assert out == ["Self-pin: v0.24.5 is not newer than the pinned v0.25.0; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


@pytest.mark.parametrize("sdlc_tag,usage_tag", [("v0.25.0", "v0.24.0"), ("v0.24.0", "v0.25.0")])
def test_sc4_2_tag_equal_to_the_newest_pin_with_an_older_pin_is_not_newer(
        monkeypatch, capsys, sdlc_tag, usage_tag):
    # The newest pin is the pinned tag; the tag is not newer than it, so SC4.2 refuses.
    # SC4.3's "every pin" does not hold (one pin is older) and nothing moves.
    code, out, fake = go(monkeypatch, capsys, "v0.25.0", pins(sdlc_tag, usage_tag))
    assert out == ["Self-pin: v0.25.0 is not newer than the pinned v0.25.0; no PR opened."]
    assert code == 0
    assert fake.issues() == []
    assert_reads_only(fake)


# SC4.3: a release tag every pin already reads ------------------------------------------

@pytest.mark.parametrize("tag", ["v0.25.1", "v0.9.0", "v10.20.30"])
def test_sc4_3_release_tag_every_pin_reads_shows_its_line(monkeypatch, capsys, tag):
    code, out, fake = go(monkeypatch, capsys, tag, pins(tag, tag))
    assert out == [f"Self-pin: every pin already reads {tag}; no PR opened."]
    assert code == 0
    assert_reads_only(fake)


# SC3.3: a pinned file that holds no pin ------------------------------------------------

def no_pin_title(tag, path):
    return f"Self-pin {tag}: {path} holds no pin; no PR opened."


def test_sc3_3_usage_page_with_no_pin_opens_a_needs_ruling_issue(monkeypatch, capsys):
    files = {SDLC_YML: sdlc_text("v0.25.0"), USAGE_MD: "# Restricted environments\n\nNo install line here.\n"}
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", files)
    title = no_pin_title("v0.25.1", USAGE_MD)
    assert out == [title]
    assert code == 0
    [issue] = fake.issues()
    assert len(issue) == 9 and issue[7] == "--body"
    assert option(issue, "--label") == "needs-ruling"
    assert option(issue, "--title") == title
    body = issue[8]
    assert "No line in the file installs the kit from its git URL at a tag." in body
    assert RUN_URL in body
    assert_reads_only(fake, issues_ok=True)


def test_sc3_3_workflow_with_no_pin_opens_a_needs_ruling_issue(monkeypatch, capsys):
    files = {SDLC_YML: "name: sdlc\njobs: {}\n", USAGE_MD: usage_text("v0.25.0")}
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", files)
    title = no_pin_title("v0.25.1", SDLC_YML)
    assert out == [title]
    assert code == 0
    [issue] = fake.issues()
    assert option(issue, "--label") == "needs-ruling"
    assert option(issue, "--title") == title
    assert_reads_only(fake, issues_ok=True)


def test_sc3_3_each_file_with_no_pin_gets_its_own_issue(monkeypatch, capsys):
    files = {SDLC_YML: "name: sdlc\n", USAGE_MD: "# page\n"}
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", files)
    titles = [option(i, "--title") for i in fake.issues()]
    assert sorted(titles) == sorted([no_pin_title("v0.25.1", SDLC_YML), no_pin_title("v0.25.1", USAGE_MD)])
    assert sorted(out) == sorted(titles)
    assert all(option(i, "--label") == "needs-ruling" for i in fake.issues())
    assert code == 0
    assert_reads_only(fake, issues_ok=True)


@pytest.mark.parametrize("sdlc,fails_on", [
    (sdlc_text("v0.25.0"), USAGE_MD),   # one file with no pin, and its issue fails
    ("name: sdlc\n", SDLC_YML),         # two files with no pin: the first issue fails
    ("name: sdlc\n", USAGE_MD),         # ... or the second
], ids=["only-issue", "first-of-two", "second-of-two"])
def test_sc3_3_a_failed_issue_create_exits_1_and_never_shows_that_title(
        monkeypatch, capsys, sdlc, fails_on):
    # The title line says an issue waits on the user: a run that filed none may not show it.
    title = no_pin_title("v0.25.1", fails_on)
    answer = FakeRepo.answer

    def failing(self, argv):
        if argv[:3] == ["gh", "issue", "create"] and option(argv, "--title") == title:
            return self.done(argv, 1, "", "could not add label: 'needs-ruling' not found\n")
        return answer(self, argv)

    monkeypatch.setattr(FakeRepo, "answer", failing)
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", {SDLC_YML: sdlc, USAGE_MD: "# page\n"})
    assert title in [option(i, "--title") for i in fake.issues()]
    assert title not in out
    assert code == 1
    assert_reads_only(fake, issues_ok=True)


@pytest.mark.parametrize("content", [
    'pip install "git+https://github.com/JJandDjango/sdlc-kit.git"\n',
    'pip install "git+https://github.com/JJandDjango/sdlc-kit.git@main"\n',
    'pip install "git+https://github.com/someone-else/other-kit.git@v0.25.0"\n',
    'pip install "git+https://github.com/JJandDjango/sdlc-kit.git@v0.25"\n',
    "",
])
def test_sc3_3_a_line_that_is_not_a_pin_of_this_repo_counts_as_no_pin(monkeypatch, capsys, content):
    files = {SDLC_YML: sdlc_text("v0.25.0"), USAGE_MD: content}
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", files)
    title = no_pin_title("v0.25.1", USAGE_MD)
    assert out == [title]
    assert [option(i, "--title") for i in fake.issues()] == [title]
    assert code == 0


def test_sc3_3_the_no_pin_issue_comes_before_the_not_newer_line(monkeypatch, capsys):
    files = {SDLC_YML: sdlc_text("v0.25.0"), USAGE_MD: "# page\n"}
    code, out, fake = go(monkeypatch, capsys, "v0.24.3", files)
    assert out == [no_pin_title("v0.24.3", USAGE_MD)]
    assert [option(i, "--title") for i in fake.issues()] == [no_pin_title("v0.24.3", USAGE_MD)]
    assert code == 0


def test_sc3_3_the_no_pin_issue_comes_before_the_already_reads_line(monkeypatch, capsys):
    files = {SDLC_YML: sdlc_text("v0.25.1"), USAGE_MD: "# page\n"}
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", files)
    assert out == [no_pin_title("v0.25.1", USAGE_MD)]
    assert [option(i, "--title") for i in fake.issues()] == [no_pin_title("v0.25.1", USAGE_MD)]
    assert code == 0


# A failed `git show` is not "holds no pin" -----------------------------------------------

REFUSAL_WORDS = ("is not a release tag", "is not newer than", "already reads", "holds no pin")


@pytest.mark.parametrize("broken_path", [SDLC_YML, USAGE_MD])
@pytest.mark.parametrize("tag,other_pin", [
    ("v0.25.1", "v0.25.1"),   # a script that skipped the file would print "already reads"
    ("v0.24.3", "v0.25.0"),   # ... or "is not newer than"
    ("v0.25.1", "v0.25.0"),   # ... or go on to open a PR
])
def test_sc3_3_a_failed_git_show_files_no_no_pin_issue_and_prints_no_refusal(
        monkeypatch, capsys, broken_path, tag, other_pin):
    other = USAGE_MD if broken_path == SDLC_YML else SDLC_YML
    text = usage_text(other_pin) if other == USAGE_MD else sdlc_text(other_pin)
    code, out, fake = go(monkeypatch, capsys, tag, {other: text}, swallow=True, broken=[broken_path])
    assert ["git", "show", f"origin/main:{broken_path}"] in fake.calls
    assert fake.issues() == []
    for line in out:
        assert not any(word in line for word in REFUSAL_WORDS), line


# A newer release tag with every pin present is not refused -----------------------------

@pytest.mark.parametrize("tag,pin", [("v0.25.1", "v0.25.0"), ("v0.10.0", "v0.9.0"), ("v1.0.0", "v0.99.99")])
def test_sp1_a_newer_release_tag_is_not_refused_and_files_no_no_pin_issue(monkeypatch, capsys, tag, pin):
    code, out, fake = go(monkeypatch, capsys, tag, pins(pin, pin), swallow=True)
    for line in out:
        assert "is not a release tag" not in line
        assert "is not newer than" not in line
        assert "already reads" not in line
        assert "holds no pin" not in line
    assert all("holds no pin" not in option(i, "--title") for i in fake.issues())
    assert ["git", "show", f"origin/main:{SDLC_YML}"] in fake.calls
    assert ["git", "show", f"origin/main:{USAGE_MD}"] in fake.calls


def test_sp1_a_tag_newer_than_the_newest_of_disagreeing_pins_is_not_refused(monkeypatch, capsys):
    # pins v0.24.0 and v0.25.0; the tag v0.25.1 is newer than the newest, so nothing refuses
    code, out, fake = go(monkeypatch, capsys, "v0.25.1", pins("v0.24.0", "v0.25.0"), swallow=True)
    assert not any("is not newer than" in line or "already reads" in line for line in out)
    assert fake.issues() == [] or all("holds no pin" not in option(i, "--title") for i in fake.issues())


# sp2-open-pr

OPEN_BOT = "sdlc-self-pin[bot]"
OPEN_APP_TOKEN = "app-token"
OPEN_RUN_TOKEN = "run-token"
OPEN_SHA = "1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b"

OPEN_CHANGELOG = "CHANGELOG.md"
OPEN_BACKLOG = "docs/backlog.md"
OPEN_TRACKED = [SDLC_YML, USAGE_MD, OPEN_CHANGELOG, OPEN_BACKLOG]

OPEN_THEORY = ("a release tag is the user's word for its self-pin, so the kit's own CI and "
               "usage page take the tag every consumer pins to.")


def open_title_of(tag):
    return f"Self-pin: the kit's own workflow and usage page take the {tag} tag"


def open_sdlc_text(tag):
    return (
        "name: sdlc\n"
        "# the v0.25.0 release changed the install line below\n"
        "jobs:\n  contracts:\n    steps:\n      - name: Install the kit\n"
        f'        run: pip install "git+https://github.com/{REPO}.git@{tag}"\n'
        '      - run: pip install "git+https://github.com/someone/other-kit.git@v0.25.0"\n'
        "      - run: python -m taskcontract validate\n"
    )


def open_usage_text(tag):
    return (
        "# Restricted environments\n\nThe last release was v0.25.0.\n\nRun the check with uv:\n\n```\n"
        f'uv run --no-project --with "sdlc-taskcontract @ git+https://github.com/{REPO}.git@{tag}" '
        "python -m taskcontract validate specs/<task-id>/contract.yaml --profile ready\n```\n\n"
        "Or with pip:\n\n```\n"
        f'pip install "git+https://github.com/{REPO}.git@{tag}"\n```\n'
    )


OPEN_CHANGELOG_TEXT = "# Changelog\n\n## 0.25.0\n\n- history names v0.16.0 and v0.25.0\n"
OPEN_BACKLOG_TEXT = "# Backlog\n\n## Next 41\n\n- open\n"


def open_words(argv):
    """The call as the failure line names it: the program and its subcommand words, with
    git's own options (-c name=value, -C dir) left out."""
    if argv[0] == "git":
        rest = argv[1:]
        while len(rest) >= 2 and rest[0] in ("-c", "-C"):
            rest = rest[2:]
        return ("git", rest[0]) if rest else ("git",)
    return tuple(argv[:3])


def open_json(prs, argv):
    """gh's answer: each PR with the fields the call asked for and no other. A PR of the table
    with `fork` set has its head branch in another repository."""
    asked = open_option(argv, "--json").split(",")
    items = []
    for p in prs:
        held = {
            "number": str(p["number"]),
            "headRefName": f'"{p["headRefName"]}"',
            "isCrossRepository": "true" if p.get("fork") else "false",
        }
        items.append("{" + ", ".join(f'"{k}": {held[k]}' for k in asked if k in held) + "}")
    return "[" + ", ".join(items) + "]"


class OpenFake:
    """The fake `run`: answers git and gh from a table, records every call, the files in the
    current directory at that moment, and the GH_TOKEN in the environment at that moment.
    `fail` is (words, nth, exit code, stderr): the nth call (from 0) with those words fails."""

    def __init__(self, tag, files, open_prs=(), pr_number=250, fail=None):
        self.tag = tag
        self.files = files
        self.open_prs = list(open_prs)
        self.pr_number = pr_number
        self.fail = fail
        self.seen = 0
        self.failed_at = None
        self.calls = []
        self.snaps = []
        self.tokens = []

    def __call__(self, argv):
        assert isinstance(argv, list) and all(isinstance(a, str) for a in argv), argv
        self.calls.append(list(argv))
        snap = {}
        for p in OPEN_TRACKED:
            f = Path(p)
            snap[p] = f.read_bytes() if f.is_file() else None
        self.snaps.append(snap)
        self.tokens.append(os.environ.get("GH_TOKEN"))
        if self.fail is not None and open_words(argv) == self.fail[0]:
            if self.seen == self.fail[1]:
                self.seen += 1
                self.failed_at = len(self.calls) - 1
                return self.done(argv, self.fail[2], "", self.fail[3])
            self.seen += 1
        return self.answer(list(argv))

    def done(self, argv, rc=0, out="", err=""):
        return subprocess.CompletedProcess(argv, rc, stdout=out, stderr=err)

    def answer(self, argv):
        if argv[:3] == ["git", "cat-file", "-t"]:
            if argv[3] == self.tag:
                return self.done(argv, 0, "tag\n")
            return self.done(argv, 128, "", "fatal: not a valid object name\n")
        if argv[:3] == ["git", "merge-base", "--is-ancestor"]:
            return self.done(argv, 0)
        if argv[:2] == ["git", "show"] and argv[2].startswith("origin/main:"):
            path = argv[2][len("origin/main:"):]
            if path in self.files:
                return self.done(argv, 0, self.files[path])
            return self.done(argv, 128, "", f"fatal: path '{path}' does not exist\n")
        if argv[:4] == ["git", "rev-list", "-n", "1"]:
            return self.done(argv, 0, OPEN_SHA + "\n")
        if argv[:3] == ["gh", "issue", "create"]:
            return self.done(argv, 0, f"{SERVER}/{REPO}/issues/301\n")
        if argv[:3] == ["gh", "pr", "list"]:
            return self.done(argv, 0, open_json(self.open_prs, argv) + "\n")
        if argv[:3] == ["gh", "pr", "create"]:
            return self.done(argv, 0, f"{SERVER}/{REPO}/pull/{self.pr_number}\n")
        return self.done(argv)

    def find(self, *prefix):
        """(index, argv) of each call that starts with `prefix`."""
        n = len(prefix)
        return [(i, c) for i, c in enumerate(self.calls) if c[:n] == list(prefix)]

    def commits(self):
        return [(i, c) for i, c in enumerate(self.calls) if c[0] == "git" and "commit" in c]

    def adds(self):
        return [(i, c) for i, c in enumerate(self.calls) if c[0] == "git" and "add" in c]


def open_load():
    assert SCRIPT.is_file(), f"{SCRIPT_REL} is missing"
    spec = importlib.util.spec_from_file_location("self_pin_under_test_sp2", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def open_setup(monkeypatch, tmp_path, tag="v0.25.1", sdlc_tag="v0.25.0", usage_tag="v0.25.0",
               open_prs=(), pr_number=250, fail=None):
    """Lay out a checkout in `tmp_path`, load the script, and set its seam and its environment.
    Returns (module, the fake, the original text of each pinned file)."""
    originals = {SDLC_YML: open_sdlc_text(sdlc_tag), USAGE_MD: open_usage_text(usage_tag)}
    on_disk = dict(originals)
    on_disk[OPEN_CHANGELOG] = OPEN_CHANGELOG_TEXT
    on_disk[OPEN_BACKLOG] = OPEN_BACKLOG_TEXT
    for p, text in on_disk.items():
        f = tmp_path / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))
    mod = open_load()
    fake = OpenFake(tag, originals, open_prs=open_prs, pr_number=pr_number, fail=fail)
    monkeypatch.setattr(mod, "run", fake)
    # a later unit's watch waits on a clock: if the script has these seams, no real time passes
    ticks = [0.0]
    monkeypatch.setattr(mod, "sleep", lambda s: ticks.__setitem__(0, ticks[0] + s), raising=False)
    monkeypatch.setattr(mod, "clock", lambda: ticks[0], raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_REPOSITORY", REPO)
    monkeypatch.setenv("GITHUB_SERVER_URL", SERVER)
    monkeypatch.setenv("GITHUB_RUN_ID", RUN_ID)
    monkeypatch.setenv("GH_TOKEN", OPEN_RUN_TOKEN)
    monkeypatch.setenv("SELF_PIN_TOKEN", OPEN_APP_TOKEN)
    monkeypatch.setenv("SELF_PIN_BOT", OPEN_BOT)
    monkeypatch.delenv("GITHUB_REF_NAME", raising=False)
    return mod, fake, originals


def open_go(monkeypatch, capsys, tmp_path, tag="v0.25.1", sdlc_tag="v0.25.0", usage_tag="v0.25.0",
            open_prs=(), pr_number=250):
    """Run `main([tag])` against a fake repo whose checkout is `tmp_path`.
    Returns (stdout lines, the fake, the original text of each pinned file)."""
    mod, fake, originals = open_setup(monkeypatch, tmp_path, tag, sdlc_tag, usage_tag,
                                      open_prs, pr_number)
    try:
        mod.main([tag])
    except (Exception, SystemExit):
        # a later unit goes on past the PR (the watch), on this fake's bare answers; these
        # tests pin the calls and the lines up to there, never the exit code of a run whose
        # calls all succeed
        pass
    out = capsys.readouterr().out.splitlines()
    return out, fake, originals


def open_go_failing(monkeypatch, capsys, tmp_path, words, nth, rc, err, open_prs, tag="v0.25.1"):
    """Run `main([tag])` with the nth call of `words` failing. Nothing is swallowed: the exit
    code is main's return. Returns (exit code, stdout lines, stderr lines, the fake)."""
    mod, fake, _ = open_setup(monkeypatch, tmp_path, tag, open_prs=open_prs,
                              fail=(words, nth, rc, err))
    code = mod.main([tag])
    cap = capsys.readouterr()
    return code, cap.out.splitlines(), cap.err.splitlines(), fake


def open_one(found, what):
    assert len(found) == 1, f"expected one {what}, got {len(found)}"
    return found[0]


def open_option(argv, name):
    assert name in argv, f"{name} missing from {argv}"
    return argv[argv.index(name) + 1]


def open_only_create(fake):
    creates = fake.find("gh", "pr", "create")
    assert len(creates) == 1, f"expected one `gh pr create`, got {fake.calls}"
    return creates[0]


def open_read(tmp_path, path):
    return (tmp_path / path).read_bytes()


def open_merges(fake):
    return fake.find("gh", "pr", "merge")


# SC1.1: a newer release tag opens one PR into main, moving both pins -------------------

def test_sc1_1_a_newer_release_tag_opens_one_pr_into_main_from_its_own_branch(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _, create = open_only_create(fake)
    assert open_option(create, "--base") == "main"
    assert open_option(create, "--head") == "self-pin/v0.25.1"


def test_sc1_1_the_branch_is_cut_from_origin_main_before_any_pin_moves(
        monkeypatch, capsys, tmp_path):
    out, fake, originals = open_go(monkeypatch, capsys, tmp_path)
    i, _ = open_one(fake.find("git", "checkout", "-b", "self-pin/v0.25.1", "origin/main"),
                    "branch cut")
    # at the branch, the files still read the old tag; the PR comes after it
    assert fake.snaps[i][SDLC_YML] == originals[SDLC_YML].encode()
    assert fake.snaps[i][USAGE_MD] == originals[USAGE_MD].encode()
    c, _ = open_one(fake.commits(), "git commit")
    p, _ = open_one(fake.find("git", "push", "origin", "self-pin/v0.25.1"), "git push")
    r, _ = open_one(fake.find("gh", "pr", "create"), "gh pr create")
    assert i < c < p < r


def test_sc1_1_the_commit_holds_both_pins_on_the_new_tag(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    c, _ = open_one(fake.commits(), "git commit")
    new_sdlc = open_sdlc_text("v0.25.1").encode()
    new_usage = open_usage_text("v0.25.1").encode()
    assert fake.snaps[c][SDLC_YML] == new_sdlc
    assert fake.snaps[c][USAGE_MD] == new_usage
    assert open_read(tmp_path, SDLC_YML) == new_sdlc
    assert open_read(tmp_path, USAGE_MD) == new_usage


def test_sc1_1_pins_that_disagree_all_move_to_the_new_tag(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, sdlc_tag="v0.24.0", usage_tag="v0.25.0")
    c, _ = open_one(fake.commits(), "git commit")
    assert fake.snaps[c][SDLC_YML] == open_sdlc_text("v0.25.1").encode()
    assert fake.snaps[c][USAGE_MD] == open_usage_text("v0.25.1").encode()
    assert out[0:1] == ["Self-pin: PR #250 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on."]


def test_sc1_1_the_branch_is_pushed_with_the_tag_in_its_name(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, tag="v1.2.10", sdlc_tag="v1.2.9",
                           usage_tag="v1.2.9")
    assert fake.find("git", "checkout", "-b", "self-pin/v1.2.10", "origin/main")
    assert fake.find("git", "push", "origin", "self-pin/v1.2.10")
    _, create = open_only_create(fake)
    assert open_option(create, "--head") == "self-pin/v1.2.10"
    assert open_option(create, "--title") == open_title_of("v1.2.10")


def test_sc1_1_the_opened_line_names_the_pr_the_tag_and_both_ends(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    assert "Self-pin: PR #250 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on." in out


def test_sc1_1_the_opened_line_is_the_first_line_and_the_pr_number_is_the_new_one(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, pr_number=317)
    assert out[:1] == ["Self-pin: PR #317 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on."]
    assert fake.find("gh", "pr", "merge", "317", "--auto")


# SC1.2: the diff changes the pin lines alone --------------------------------------------

def test_sc1_2_only_the_pin_lines_change_and_no_other_byte_moves(monkeypatch, capsys, tmp_path):
    out, fake, originals = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    for path, old_tag in ((SDLC_YML, "v0.25.0"), (USAGE_MD, "v0.25.0")):
        old_lines = originals[path].splitlines(keepends=True)
        new_lines = open_read(tmp_path, path).decode("utf-8").splitlines(keepends=True)
        assert len(old_lines) == len(new_lines)
        changed = [(o, n) for o, n in zip(old_lines, new_lines) if o != n]
        assert changed, f"{path} did not change"
        for o, n in changed:
            assert f"git+https://github.com/{REPO}.git@{old_tag}" in o
            assert n == o.replace(f"{REPO}.git@{old_tag}", f"{REPO}.git@v0.25.1")
    # the lines that name an older tag, and another repo's pin, stand
    new_sdlc = open_read(tmp_path, SDLC_YML).decode("utf-8")
    assert "# the v0.25.0 release changed the install line below\n" in new_sdlc
    assert "git+https://github.com/someone/other-kit.git@v0.25.0" in new_sdlc
    assert "The last release was v0.25.0.\n" in open_read(tmp_path, USAGE_MD).decode("utf-8")


def test_sc1_2_a_pinned_file_with_two_pin_lines_moves_both(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    text = open_read(tmp_path, USAGE_MD).decode("utf-8")
    assert text.count(f"{REPO}.git@v0.25.1") == 2
    assert f"{REPO}.git@v0.25.0" not in text


def test_sc1_2_changelog_and_backlog_stand_as_they_were(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    c, _ = open_one(fake.commits(), "git commit")
    assert fake.snaps[c][OPEN_CHANGELOG] == OPEN_CHANGELOG_TEXT.encode()
    assert fake.snaps[c][OPEN_BACKLOG] == OPEN_BACKLOG_TEXT.encode()
    assert open_read(tmp_path, OPEN_CHANGELOG) == OPEN_CHANGELOG_TEXT.encode()
    assert open_read(tmp_path, OPEN_BACKLOG) == OPEN_BACKLOG_TEXT.encode()


def test_sc1_2_the_commit_stages_the_two_pinned_files_and_nothing_else(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    adds = fake.adds()
    assert adds, "no `git add` call"
    args = [a for _, c in adds for a in c[c.index("add") + 1:]]
    assert SDLC_YML in args and USAGE_MD in args
    assert OPEN_CHANGELOG not in args and OPEN_BACKLOG not in args
    for broad in ("-A", "--all", ".", "-a", "-u", "--update"):
        assert broad not in args, f"a broad `git add` ({broad})"
    c, commit = open_one(fake.commits(), "git commit")
    for flag in ("-a", "-am", "--all"):
        assert flag not in commit
    assert all(i < c for i, _ in adds)


def test_sc1_2_a_file_that_does_not_move_is_not_staged(monkeypatch, capsys, tmp_path):
    # unreachable by pin values (a tag newer than the newest pin moves every pin), so the
    # check is that the staged paths are exactly the pinned files that this run edited
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, sdlc_tag="v0.24.0", usage_tag="v0.25.0")
    _ = open_only_create(fake)
    args = [a for _, c in fake.adds() for a in c[c.index("add") + 1:]]
    assert sorted(a for a in args if a != "--") == sorted([SDLC_YML, USAGE_MD])


# SC1.3: the title, the body and the commit name the tag and its SHA ----------------------

def test_sc1_3_the_title_reads_the_verbatim_line(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _, create = open_only_create(fake)
    assert open_option(create, "--title") == (
        "Self-pin: the kit's own workflow and usage page take the v0.25.1 tag")


def test_sc1_3_the_body_names_the_tag_the_sha_the_pins_and_the_run(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _, create = open_only_create(fake)
    body = open_option(create, "--body")
    lines = body.splitlines()
    assert lines[0] == (
        f"The v0.25.1 tag points at {OPEN_SHA[:12]}. This PR moves each pin from v0.25.0 to v0.25.1:")
    assert f"- {SDLC_YML}" in lines
    assert f"- {USAGE_MD}" in lines
    assert RUN_URL in body
    assert "Auto-merge is on; test and contracts gate it." in body


def test_sc1_3_the_body_names_the_sha_of_the_tag_read_by_rev_list(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    assert fake.find("git", "rev-list", "-n", "1", "v0.25.1")
    _, create = open_only_create(fake)
    assert OPEN_SHA[:12] in open_option(create, "--body")


def test_sc1_3_the_commit_message_holds_title_body_line_and_the_trailers(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    _, commit = open_one(fake.commits(), "git commit")
    msg = open_option(commit, "-m")
    lines = msg.splitlines()
    assert lines[0] == open_title_of("v0.25.1")
    assert lines[1] == ""
    assert lines[2] == (
        f"The v0.25.1 tag points at {OPEN_SHA[:12]}. This PR moves each pin from v0.25.0 to v0.25.1:")
    last_paragraph = msg.rstrip("\n").split("\n\n")[-1].splitlines()
    assert last_paragraph == ["Contract: self-pin", f"Theory: {OPEN_THEORY}"]


def test_sc1_3_the_commit_author_is_the_app_bot(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    _, commit = open_one(fake.commits(), "git commit")
    assert commit[0] == "git"
    assert any(OPEN_BOT in a for a in commit), f"the bot {OPEN_BOT} is in no argument of {commit}"


# SC2.3: auto-merge for the opened PR alone -----------------------------------------------

def test_sc2_3_auto_merge_turns_on_for_the_opened_pr_after_it_exists(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    r, _ = open_one(fake.find("gh", "pr", "create"), "gh pr create")
    m, merge = open_one(open_merges(fake), "gh pr merge")
    assert merge[:4] == ["gh", "pr", "merge", "250"]
    assert "--auto" in merge and "--merge" in merge
    assert r < m


@pytest.mark.parametrize("number", [250, 7, 1234])
def test_sc2_3_the_pr_number_comes_from_the_url_gh_pr_create_prints(
        monkeypatch, capsys, tmp_path, number):
    others = [{"number": 3, "headRefName": "feature/x"}, {"number": 99, "headRefName": "fix/y"}]
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=others, pr_number=number)
    _, merge = open_one(open_merges(fake), "gh pr merge")
    assert merge[3] == str(number)
    assert f"Self-pin: PR #{number} opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on." in out


def test_sc2_3_no_other_pr_gets_auto_merge_and_no_merge_is_immediate(monkeypatch, capsys, tmp_path):
    open_prs = [
        {"number": 7, "headRefName": "feature/x"},
        {"number": 249, "headRefName": "self-pin/v0.25.0"},
        {"number": 260, "headRefName": "self-pin/v0.26.0"},
        {"number": 31, "headRefName": "self-pin/v0.9.0"},
    ]
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=open_prs)
    _ = open_only_create(fake)
    calls = open_merges(fake)
    assert [c[3] for _, c in calls] == ["250"]
    for _, c in calls:
        assert "--auto" in c
        assert "--admin" not in c


def test_sc2_3_the_run_never_reads_or_writes_the_ruleset_or_its_bypass(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path)
    _ = open_only_create(fake)
    assert open_merges(fake)
    for c in fake.calls:
        text = " ".join(c).lower()
        assert "ruleset" not in text, c
        assert "bypass" not in text, c
        assert c[:2] != ["gh", "api"] or "-X" not in c, c


def test_sc2_3_a_rerun_for_a_tag_with_an_open_pr_opens_no_second_pr(monkeypatch, capsys, tmp_path):
    open_prs = [{"number": 250, "headRefName": "self-pin/v0.25.1"},
                {"number": 7, "headRefName": "feature/x"}]
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=open_prs)
    assert fake.find("gh", "pr", "create") == []
    assert fake.find("git", "checkout") == []
    assert fake.find("git", "push") == []
    assert fake.commits() == []
    assert [c[3] for _, c in open_merges(fake)] == ["250"]
    assert "--auto" in open_merges(fake)[0][1]
    assert "Self-pin: PR #250 is open for v0.25.1; watching it again." in out
    assert open_read(tmp_path, SDLC_YML) == open_sdlc_text("v0.25.0").encode()


@pytest.mark.parametrize("own", [
    [],
    [{"number": 250, "headRefName": "self-pin/v0.25.1"}],
], ids=["fork-alone", "fork-beside-own"])
def test_sc2_3_a_fork_pr_with_the_tags_branch_name_never_gets_auto_merge(
        monkeypatch, capsys, tmp_path, own):
    """Anyone can name a fork's branch self-pin/{tag}; only this repository's branch is ours."""
    fork = {"number": 66, "headRefName": "self-pin/v0.25.1", "fork": True}
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=[fork, *own])
    assert [c[3] for _, c in open_merges(fake)] == ["250"]
    assert len(fake.find("gh", "pr", "create")) == (0 if own else 1)
    assert not any("#66" in line for line in out), out


# The older self-pin PR closes ---------------------------------------------------------------


def test_sp2_a_fork_pr_with_an_older_tags_branch_name_is_never_closed(
        monkeypatch, capsys, tmp_path):
    open_prs = [{"number": 66, "headRefName": "self-pin/v0.25.0", "fork": True},
                {"number": 249, "headRefName": "self-pin/v0.25.0"}]
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=open_prs)
    assert [c[3] for _, c in fake.find("gh", "pr", "close")] == ["249"]
    assert not any("#66" in line for line in out), out


OPEN_OLDER = [
    {"number": 249, "headRefName": "self-pin/v0.25.0"},    # before the new tag: closes
    {"number": 31, "headRefName": "self-pin/v0.9.0"},      # before it by number, after it by string
    {"number": 260, "headRefName": "self-pin/v0.26.0"},    # a later tag: stays
    {"number": 12, "headRefName": "feature/x"},            # not a self-pin PR: stays
    {"number": 13, "headRefName": "self-pin/v0.25.1-rc1"}, # not a release form: stays
    {"number": 14, "headRefName": "self-pin/main"},        # stays
]


def test_sp2_each_self_pin_pr_of_an_earlier_tag_closes_with_a_comment_and_its_branch(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    closes = fake.find("gh", "pr", "close")
    assert sorted(c[3] for _, c in closes) == ["249", "31"]
    for _, c in closes:
        assert c[:3] == ["gh", "pr", "close"]
        assert open_option(c, "--comment") == "Superseded by #250 (v0.25.1)."
        assert "--delete-branch" in c


def test_sp2_a_close_comes_after_the_new_pr_exists(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    r, _ = open_one(fake.find("gh", "pr", "create"), "gh pr create")
    closes = fake.find("gh", "pr", "close")
    assert closes
    assert all(r < i for i, _ in closes)


def test_sp2_a_close_prints_its_line_after_the_opened_line(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    opened = "Self-pin: PR #250 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on."
    assert opened in out
    for n in (249, 31):
        line = f"Self-pin: PR #{n} closed; superseded by #250."
        assert line in out
        assert out.index(opened) < out.index(line)
    assert not any(line.startswith("Self-pin: PR #260 closed") for line in out)


def test_sp2_a_later_tag_a_non_self_pin_pr_and_odd_heads_are_never_closed(
        monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    _ = open_only_create(fake)
    closed = {c[3] for _, c in fake.find("gh", "pr", "close")}
    assert closed == {"249", "31"}
    assert closed.isdisjoint({"260", "12", "13", "14", "250"})


def test_sp2_with_no_older_self_pin_pr_nothing_closes(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path,
                           open_prs=[{"number": 12, "headRefName": "feature/x"}])
    _ = open_only_create(fake)
    assert fake.find("gh", "pr", "close") == []
    assert not any(" closed; superseded by " in line for line in out)


def test_sp2_open_prs_are_read_with_gh_pr_list_before_any_write(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    r, _ = open_one(fake.find("gh", "pr", "create"), "gh pr create")
    lists = fake.find("gh", "pr", "list")
    assert lists
    first_write = min(i for i, c in enumerate(fake.calls)
                      if c[:2] == ["git", "checkout"] or c[:3] == ["gh", "pr", "create"])
    assert lists[0][0] < first_write <= r


# The App's token writes the PR; the run's own token reads the list -----------------------

@pytest.mark.parametrize("prefix", [
    ("gh", "pr", "create"),
    ("gh", "pr", "merge"),
    ("gh", "pr", "close"),
], ids=["pr-create", "pr-merge", "pr-close"])
def test_sp2_gh_writes_run_under_the_app_token(monkeypatch, capsys, tmp_path, prefix):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    found = fake.find(*prefix)
    assert found, f"no {' '.join(prefix)} call"
    for i, c in found:
        assert fake.tokens[i] == OPEN_APP_TOKEN, f"{c} ran under {fake.tokens[i]!r}"


def test_sp2_gh_pr_list_runs_under_the_runs_own_token(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    lists = fake.find("gh", "pr", "list")
    assert lists, "no `gh pr list` call"
    for i, c in lists:
        assert fake.tokens[i] == OPEN_RUN_TOKEN, f"{c} ran under {fake.tokens[i]!r}"
    # the writes that follow run under the App's token, so one token for every call fails
    creates = fake.find("gh", "pr", "create")
    assert creates and all(fake.tokens[i] == OPEN_APP_TOKEN for i, _ in creates)


def test_sp2_gh_token_reads_the_runs_token_again_after_the_writes(monkeypatch, capsys, tmp_path):
    out, fake, _ = open_go(monkeypatch, capsys, tmp_path, open_prs=OPEN_OLDER)
    creates = fake.find("gh", "pr", "create")
    assert creates and all(fake.tokens[i] == OPEN_APP_TOKEN for i, _ in creates)
    assert os.environ.get("GH_TOKEN") == OPEN_RUN_TOKEN


# A failed call of the PR path ------------------------------------------------------------

OPEN_FAILS = [
    pytest.param(("gh", "pr", "list"), 0, 4, id="pr-list"),
    pytest.param(("git", "rev-list"), 0, 128, id="rev-list"),
    pytest.param(("git", "checkout"), 0, 128, id="checkout"),
    pytest.param(("git", "add"), 0, 128, id="add"),
    pytest.param(("git", "commit"), 0, 1, id="commit"),
    pytest.param(("git", "push"), 0, 128, id="push"),
    pytest.param(("gh", "pr", "create"), 0, 2, id="pr-create"),
    pytest.param(("gh", "pr", "merge"), 0, 3, id="pr-merge"),
    pytest.param(("gh", "pr", "close"), 0, 5, id="pr-close-first"),
    pytest.param(("gh", "pr", "close"), 1, 6, id="pr-close-second"),
]

OPEN_READS_GIT = {"cat-file", "merge-base", "show", "rev-list", "rev-parse", "status", "diff",
                  "log", "fetch"}
OPEN_READS_GH = {("gh", "pr", "list"), ("gh", "pr", "view"), ("gh", "pr", "checks")}
OPEN_UNTRUE = ("auto-merge on", " opened for ", "is open for", " closed; superseded by ")


def open_err_of(words):
    return f"hint: noise before the {' '.join(words)} failure\nfatal: {' '.join(words)} refused\n"


def open_fail_line(words, rc):
    return f"Self-pin: {' '.join(words)} failed (exit {rc}): fatal: {' '.join(words)} refused"


def open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_go_failing(
        monkeypatch, capsys, tmp_path, words, nth, rc, open_err_of(words), OPEN_OLDER)
    assert fake.failed_at is not None, f"the run made no call {nth} of {' '.join(words)}"
    return code, out, err, fake


@pytest.mark.parametrize("words,nth,rc", OPEN_FAILS)
def test_sp2_a_failed_call_exits_1_and_prints_its_line_on_stderr(
        monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    assert open_fail_line(words, rc) in err
    assert open_fail_line(words, rc) not in out
    # the last line of its stderr, and only that line
    assert not any("noise before" in line for line in err)


@pytest.mark.parametrize("words,nth,rc", OPEN_FAILS)
def test_sp2_a_failed_call_is_followed_by_no_git_or_gh_write(
        monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    for argv in fake.calls[fake.failed_at + 1:]:
        w = open_words(argv)
        ok = (w[0] == "git" and w[1] in OPEN_READS_GIT) or w in OPEN_READS_GH
        assert ok, f"a write after the failed {' '.join(words)}: {argv}"


@pytest.mark.parametrize("words,nth,rc", [p for p in OPEN_FAILS if p.values[0][-1] != "close"])
def test_sp2_a_failed_call_before_the_closes_shows_no_opened_open_or_closed_line(
        monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    for line in out:
        for word in OPEN_UNTRUE:
            assert word not in line, f"{line!r} stands after a failed {' '.join(words)}"


@pytest.mark.parametrize("nth,rc", [(0, 5), (1, 6)], ids=["first-close", "second-close"])
def test_sp2_a_failed_close_keeps_the_opened_line_and_shows_no_closed_line_for_that_pr(
        monkeypatch, capsys, tmp_path, nth, rc):
    words = ("gh", "pr", "close")
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    assert "Self-pin: PR #250 opened for v0.25.1 (v0.25.0 to v0.25.1); auto-merge on." in out
    failed_pr = fake.calls[fake.failed_at][3]
    assert open_fail_line(words, rc) in err
    assert not any(line.startswith(f"Self-pin: PR #{failed_pr} closed") for line in out)
    # a close line stands only for a PR whose close call succeeded
    succeeded = {c[3] for i, c in fake.find("gh", "pr", "close") if i != fake.failed_at}
    for line in out:
        if " closed; superseded by " in line:
            assert line.split("#")[1].split(" ")[0] in succeeded, line


def test_sp2_a_rerun_whose_merge_fails_exits_1_names_the_call_and_writes_no_more(
        monkeypatch, capsys, tmp_path):
    words = ("gh", "pr", "merge")
    open_prs = [{"number": 250, "headRefName": "self-pin/v0.25.1"},
                {"number": 249, "headRefName": "self-pin/v0.25.0"}]
    code, out, err, fake = open_go_failing(
        monkeypatch, capsys, tmp_path, words, 0, 3, open_err_of(words), open_prs)
    assert fake.failed_at is not None
    assert fake.calls[fake.failed_at][:4] == ["gh", "pr", "merge", "250"]
    assert code == 1
    assert open_fail_line(words, 3) in err
    assert not any("auto-merge on" in line or " opened for " in line for line in out)
    for argv in fake.calls[fake.failed_at + 1:]:
        w = open_words(argv)
        assert (w[0] == "git" and w[1] in OPEN_READS_GIT) or w in OPEN_READS_GH, argv


@pytest.mark.parametrize("words,nth,rc", [
    pytest.param(("gh", "pr", "create"), 0, 2, id="pr-create"),
    pytest.param(("gh", "pr", "merge"), 0, 3, id="pr-merge"),
    pytest.param(("gh", "pr", "close"), 0, 5, id="pr-close-first"),
    pytest.param(("gh", "pr", "close"), 1, 6, id="pr-close-second"),
])
def test_sp2_gh_token_reads_the_runs_token_again_after_a_failed_write(
        monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    # the failed write ran under the App's token, so this is no vacuous check
    assert fake.tokens[fake.failed_at] == OPEN_APP_TOKEN
    assert os.environ.get("GH_TOKEN") == OPEN_RUN_TOKEN


@pytest.mark.parametrize("words,nth,rc", [p for p in OPEN_FAILS if p.values[0][0] != "gh"
                                          or p.values[0][-1] == "list"])
def test_sp2_gh_token_reads_the_runs_token_again_after_a_failed_read_or_git_call(
        monkeypatch, capsys, tmp_path, words, nth, rc):
    code, out, err, fake = open_fail_run(monkeypatch, capsys, tmp_path, words, nth, rc)
    assert code == 1
    assert os.environ.get("GH_TOKEN") == OPEN_RUN_TOKEN
