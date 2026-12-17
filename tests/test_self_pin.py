"""Tests of the self-pin script, unit sp1-read-pins (contract `self-pin`).

The script, `.github/scripts/self_pin.py`, is loaded by path (as `test_herdr_start.py` loads
`loop.py`). Every git and gh call goes through its one `run(argv)` seam, which these tests
replace with a fake repo: no network, no real git. This unit covers the read and the refusals:
SC4.1 (not a release tag), SC4.2 and SC4.3 (not newer, already pinned), SC3.3 (a pinned file
that holds no pin). Later units add the PR, the watch and the workflow file.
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
