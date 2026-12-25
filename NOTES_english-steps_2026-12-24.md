# Notes - English steps that translate to code (2026-12-24)

Status: backlog, for later (the user, session 263). Material for the
interview's materials step (O5) when this becomes a feature. No
contract, no ratified term.

## The idea

An LLM writes a program's logic as English steps. A checker rejects each
line that matches no phrase, and the LLM rewrites until every line
passes. A program then translates the steps to code, with no LLM. So the
written intent means exactly one thing, and a person can read it before
any code exists.

Three rules make it exact:

1. One phrase for each construct.
2. One reading for each line. A name is created before it is used.
3. One result in every language. The remainder of -7 divided by 3 is 2 in
   Python and -1 in C#, C++ and Rust, so each phrase needs a written
   definition and tests that run in every target.

It does not show that the steps say what the user meant. The user's
reading and the scenarios do that.

## Words

- **Construct**: one thing a language can express.
- **Phrase**: its one English wording.
- **Translation**: how a target language writes it.

The construct taxonomy has five kinds: declaration, action, control flow,
exit (leaves early: stop, go to the next, return, fail) and expression.

## Phrases so far

The user's own wordings: "Create a variable" (not "Let") and "Iterate
over" (not "For each"). The rest are Claude's proposals. Each action
opens with a verb. Backticks mark a name, double quotes mark literal
text. No phrase for `lambda`, `global` or `nonlocal`.

| Construct | Phrase | Python |
|---|---|---|
| Variable | Create a variable `repo panes`, an empty list of records. | `repo_panes = []` |
| Constant | Create a constant `own pane` from ... | `own_pane = ...` |
| Assign | Set `git folder` to ... | `git_folder = ...` |
| Add to a list | Add `entry` to `repo panes`. | `repo_panes.append(entry)` |
| Remove | Remove `pane` from `panes`. | `del panes[pane]` |
| Print | Print "Fizz". | `print("Fizz")` |
| Run a command | Run the command "git ...". | `run([...])` |
| Over a collection | Iterate over `entries`, calling each one `entry`: | `for entry in entries:` |
| Over a map | Iterate over `folders`, calling each key `a` and each value `b`: | `for a, b in folders.items():` |
| Over numbers | Iterate from 1 to 3, calling each number `attempt`: | `for attempt in range(1, 4):` |
| While | Repeat while ...: | `while ...:` |
| Skip one | Go to the next `entry`. | `continue` |
| End a loop | Stop iterating. / Stop repeating. | `break` |
| Branch | If ..., / Otherwise, if ..., / Otherwise, | `if` / `elif` / `else` |
| Choose | Choose by `kind`: / When it is ...: / When it is anything else: | `match` / `case` / `case _` |
| Function | Function `find repo panes`, with Inputs and Returns | `def` |
| Return | Return ... | `return` |
| Try | Try to: / If that fails: / Whether or not that fails: | `try` / `except` / `finally` |
| Fail | Fail with "...". | `raise` |
| Require | Require that ... | `assert` |
| Resource | Open `file`, and close it when done: | `with` |
| Import | Use `json`. / Use `Path` from `pathlib`. | `import` / `from` |
| Record type | Entity `pane` | `class` |
| Named type | Type `folder map`: ... | `type` |
| Divisible | `number` is divisible by 3 | `number % 3 == 0` |

Left out of a first version: `yield`, `async`, `await`.

## Known gaps

- Ownership: "Add `entry` to `repo panes`" does not say copy, move or
  borrow. Python and C# do not need it. Rust and C++ do.
- Rust has no exceptions, so "Try to" becomes a check on a returned value.
- Commands must stay replaceable in tests: `herdr_loop.py` passes `run`
  as a parameter, and the English version first dropped it.

## Sources (checked 2026-12-24)

- Blockly (Apache-2.0): English block labels, one translation function
  for each language. The closest design. Its phrases are in
  https://github.com/google/blockly/blob/master/msg/json/en.json. No
  built-in C#, C++ or Rust.
- Funcons (https://github.com/plancomps/CBS-beta, no license listed): a
  research library of language-independent constructs. Take the taxonomy.
- Code Thesaurus (https://github.com/codethesaurus/codethesaur.us,
  AGPL-3.0): constructs across 26 languages. A checklist only: its C#
  `foreach` sample does not compile.
- Pytra (https://github.com/yaneurao/Pytra, Apache-2.0): Python to C++,
  Rust, C# and others. Not tried. Last updated in May 2026.

One search found no restricted English that compiles to several
languages with no LLM.

## The proposed trial

About ten phrases, Python only. Translate FizzBuzz, then `repo_panes`
(`herdr/herdr_loop.py:250-275`), and put the result in the launcher. It
passes when the launcher's tests still pass. Claude's recommendation: a
repo of its own, C# as the second language, Rust and C++ after a rule
for ownership.
