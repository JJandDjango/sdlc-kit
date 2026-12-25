# herdr

The SDLC kit's three herdr tools, opt-in: nothing runs them unless you name
them, and the kit's core imports nothing from this folder (ADR 0043). They
lived in a second repo, `E:\herdr-sdlc`, until session 174; its history
stays there. `{kit}` below is the kit's folder: a clone, or the plugin's
install.

`herdr_seat.py` is the hook for the kit's
tree pane: when `python -m taskcontract tree --follow` arrives at an
approval, the kit runs its `tree: notify:` command; this hook is that
command. It flags the seat in herdr's sidebar, shows a toast, and clears
the flag once the seat is answered. `herdr_loop.py` is the session loop's
launcher, and `herdr_start.py` starts it (both below).

Status: 🔴 not built, 🟡 built, not verified, 🟢 verified (Two-Key PASS).

## The session loop's launcher

`herdr_loop.py` restarts a Claude session in its herdr pane each time the
session wraps, until the user is needed. The kit's `/sdlc loop on` turns a
repo's loop on, and the session writes the loop's files under `{git
folder}/sdlc-loop/` (the kit's `workflows/tools/loop.py`). Start the
launcher in a pane of your own, naming the Claude pane, or naming none:

    python {kit}\herdr\herdr_loop.py w9:p1
    python {kit}\herdr\herdr_loop.py

With no pane, the launcher reads `herdr pane list` and watches the one Claude
pane of its own repo, printing `herdr-loop: watching pane {pane} ({cwd})`. With
no loop on, it prints the no-loop line for the repo; with no Claude pane, or
two or more, it prints `herdr-loop: no Claude pane in {repo}; start Claude
there or name its pane` or `herdr-loop: {n} Claude panes in {repo}: {panes};
name one`, and exits 2. A list that fails, or does not parse, prints `herdr-loop:
cannot list herdr's panes (herdr exit {N})` on stderr and exits 2. A pane id of
the launcher's own pane is refused.

Features (the kit's session-loop contract, units l2 and l3, and the follow and
the start of `launcher-finds-pane`):

1. 🟢 **Restart** (l2). Within 60 seconds of a `continue` sentinel, the
   launcher waits until the pane reads idle or done (herdr's two ready
   states), types `/clear` and Enter, then 3 seconds later
   `/sdlc:resume-session` and Enter, and prints
   `herdr-loop: restarted pane {pane} at {position}`.
2. 🟢 **Quiet ends** (l2). On a `self-wrap` or `pick` sentinel it prints
   `herdr-loop: the loop stopped: {kind}` and exits 0. With the loop
   turned off it prints `herdr-loop: the session loop is off` and exits 0.
   With no loop on at its start it prints `herdr-loop: no session loop is
   on in pane {pane}; run /sdlc loop on there` and exits 2. In each case,
   and while no sentinel is there, it types nothing.
3. 🟢 **Stops** (l3). Two strikes in a row (two sessions that end at the
   position they started from), Claude gone from the pane with no
   sentinel and no single Claude pane of the repo within 5 minutes (see
   Follow), or a session whose transcript shows no change for 60 minutes:
   typing nothing, it files one `needs-ruling` issue from the pane's
   folder, shows a herdr toast, removes `loop.json`, prints
   `herdr-loop: session-loop stopped: ...` and exits 1. A sentinel of an
   unknown kind is left in place and ends at the hang check.

4. 🟢 **Sidebar** (contract `session-loop-sidebar`). The launcher reports the
   loop's state to herdr's sidebar, source `sdlc-loop`: on the pane,
   `sdlc_position`, `sdlc_strikes` and `sdlc_status` (`waiting {N}m left`
   while a stop waits, or one of the five stop reasons); on the pane's
   space, `sdlc_loop`, at `stopped: session exited` only. To show them, add
   these rows to your herdr config (the kit never writes it):

       [ui]
       sidebar_width = 30

       [ui.sidebar.agents.rows_by_agent]
       claude = [["state_icon", "machine", "workspace", "tab"], ["agent"], ["$sdlc_position"], ["$sdlc_strikes"], ["$sdlc_status"]]

       [ui.sidebar.spaces]
       rows = [["state_icon", "workspace"], ["branch", "git_status"], ["$sdlc_loop"]]

   `sidebar_width = 30` lets the longest reason fit. Measured on herdr
   0.9.5. After the edit, run `herdr server reload-config`: a detach and
   reattach keeps the old config. A new launcher shows the three rows empty
   until its first restart, stop or waiting stop. A launcher that is killed
   (Ctrl-C, its pane closed) leaves its tokens showing; the next launcher
   start clears them.

5. 🟢 **Follow** (contract `launcher-finds-pane`, unit lf3). When Claude
   leaves the watched pane with no sentinel, the launcher reads `herdr pane
   list` at each poll for up to 5 minutes. With one other Claude pane of the
   repo, it prints `herdr-loop: Claude moved from pane {old} to pane {new};
   watching {new}`, files no issue, clears the old pane's three sidebar
   tokens, reports the position, the strikes and the status on the new pane,
   and watches that pane from then on. With none or several it waits, and at
   5 minutes it stops as in Stops, the old pane's entry showing `stopped:
   session exited`. Claude back in the old pane ends the wait with no line. A
   `continue` sentinel waits for the follow to end. A Claude pane in a
   worktree of the repo is never found, since its git folder is its own.

6. 🟡 **Start** (contract `launcher-finds-pane`, unit lf4). `herdr_start.py`
   starts the launcher for the pane that runs the session, so you need not
   open a pane for it. The kit's `/sdlc:resume-session` runs it in a herdr
   pane, from the repo root, and shows its line. A skill of your own named
   `resume-session` wins the bare `/resume-session`; the launcher types
   `/sdlc:resume-session`, which always reaches the kit's skill. To have
   `/sdlc loop on` start it too, add to the repo's `.sdlc/config.yaml`:

       loop:
         start: python {kit}/herdr/herdr_start.py

   `loop.py on` then runs that command at the repo root after its own line,
   for up to 30 seconds, and shows its lines; `loop.py on --no-start` runs
   none. The start checks, in order, each before any write: `HERDR_PANE_ID`
   is set; the repo's git folder holds `sdlc-loop/` (no loop has run there:
   no line); `off.json` is absent, which `/sdlc loop off` writes and `/sdlc
   loop on` removes (no automatic stop writes it); no launcher is alive. A
   launcher is alive when `launcher.json` in the loop folder names a `pid`
   that is a running python process, or a pane whose foreground `argv`
   holds `herdr_loop.py` (herdr on Windows lists only the pane's `pwsh`, so
   there the pid finds it); the launcher keeps that file from its watching
   line to every exit. With none alive the start takes the start lock
   (below). When `loop.json` is absent it runs `loop.py on --no-start`. It
   then reads the pane's space and takes the repo's own tab there, or, with
   that one not free, opens a tab, with no focus (the own tab, below). It runs
   `python {kit}\herdr\herdr_loop.py {pane}` in the tab, naming the
   session's pane, so two Claude panes in the repo never stop it. It prints
   at most one of these lines of its own and exits 0 on every path:

       herdr-loop: launcher started in tab {tab}, watching pane {pane}
       herdr-loop: the loop was turned off by /sdlc loop off; no launcher started
       herdr-loop: not in a herdr pane; no launcher started
       herdr-loop: cannot start the launcher (herdr exit {N})

   With a live launcher it prints no line of its own, and without `--resume`
   it prints nothing in a repo where no loop has run.

   **The own tab.** After it types, the start records the tab and its pane in
   `tab.json` in the loop folder. A later start types into that pane only when
   herdr's lists show the recorded tab labelled `sdlc-loop`, holding that one
   pane, with no agent, at the repo's top folder. In every other case it opens
   a new tab: it types into no other `sdlc-loop` tab, and it closes and
   renames none.

   **The start lock.** `start.lock` in the loop folder, made with `O_CREAT |
   O_EXCL`, lets one start at a time go on, so two starts at once start one
   launcher. The lock's age is now less its `at`, the local time with its UTC
   offset, else (no `at` that parses with an offset) less the file's modified
   time. A start that meets a lock under 60 seconds old, and at most 60
   seconds in the future, prints nothing and changes nothing. A lock 60
   seconds old or more is stale, one more than 60 seconds in the future is
   abandoned, and the start takes either one over. Two exceptions can type
   twice: two starts that remove one such lock at the same moment, and two
   starts either side of a large clock change (the machine's clock set by more
   than 60 seconds). A clock set back by up to 60 seconds lets a lock stop a
   start for that much longer.
   With the lock held, the start checks for a live launcher again, and with one
   alive it removes its lock and ends, with nothing typed and no line.
   The launcher removes the lock at its watching line, and a start that cannot
   start removes its own.

   `/sdlc:resume-session` runs it with `--resume`, and the checks change.
   Outside a herdr pane, or with no `.sdlc/config.yaml` at the repo root, it
   prints nothing and writes nothing. A loop that is off, also by `/sdlc loop
   off`, is turned on, and the line of `loop.py on` shows before the start's
   own. With `--resume --no-loop` (`/sdlc:resume-session no-loop`) a loop that
   is off stays off: the start prints `The session loop stays off (no-loop).`
   and starts no launcher. With the loop on, `--no-loop` changes nothing.

   Not measured: whether `herdr pane run` right after `herdr tab
   create` waits for the new PowerShell's prompt; the live receipt measures
   it.

It calls herdr and `gh` by argument lists, never through a shell (Git Bash
rewrites `/clear`). The launcher types only into the pane it watches: after a
follow, the old pane gets no keystroke. The start sends no text or keys; it
runs the launcher's command in the repo's own `sdlc-loop` tab or a new one.

## The tree pane's hook: features

1. 🟢 **Seat flag.** At each arrival at an approval, the tree pane shows in
   herdr's sidebar as agent `sdlc`, state `blocked`, with the seat as its
   message: `approve-tests for tree-view/t6-query-face`.
2. 🟢 **The flag clears.** Once the pane's first line stops reading
   `waiting on a seat`, the hook releases the flag; Ctrl-C in the pane
   releases it too. When the line names a different seat, the hook leaves
   the flag to that seat's hook.
3. 🟢 **Toast.** At each arrival, a herdr toast titled `waiting on a seat`
   shows the seat and plays the request sound.

Struck for now: a herdr key action that opens the pane.

Known edges, from Two-Key's advisories (2026-09-23, PASS at round 1):
a Ctrl-C in the instant between the report and the watch does not
release; an `SDLC_NODE` with no `/` gives the seat `<node> for `; a Ctrl-C
during the release sends it twice, harmlessly; a report exit code outside
0 to 255 is truncated by the OS. A manual `release-agent` needs a `--seq`
above the hook's, which is the time in milliseconds.

## Setup

In a repo's `.sdlc/config.yaml`:

    tree:
      notify: python {kit}/herdr/herdr_seat.py

Then run `python -m taskcontract tree --follow` in a herdr pane.

## Why the tree pane carries the flag

Measured on herdr 0.9.0 and 0.9.1 (2026-09-23): an outside `herdr pane
report-agent --state blocked` never changes a Claude pane's state, idle or
working, from any source, with or without the session id; `herdr agent
explain` shows herdr reads Claude's state only from its screen-detection
rules. On a pane with no detected agent, the same report shows as the named
agent in that state, and `release-agent` clears it. The tree pane is such a
pane, and the notify command inherits its `HERDR_PANE_ID`.

## Interface

`herdr_seat.py` is one stdlib-only Python module, run as a script.

**Environment in.** The kit runs the command through the shell at the
repo root, with the tree pane's environment plus `SDLC_NODE`, the
approval task's full id (`tree-view/t6-query-face/approve-tests`).
herdr sets `HERDR_ENV=1` and `HERDR_PANE_ID` in its panes; the herdr
binary is `HERDR_BIN_PATH` when set and non-empty, else `herdr`.

When `HERDR_ENV` is not `1`, or `HERDR_PANE_ID` or `SDLC_NODE` is missing
or empty, the hook calls nothing and exits 0.

**The seat.** `SDLC_NODE` splits at its last `/`: the approval after it,
the unit before it. The seat is `<approval> for <unit>`; the pane's
waiting line for it is `waiting on a seat: <seat>`.

**herdr calls out**, in this order, `<pane>` being `HERDR_PANE_ID`:

1. `herdr pane report-agent <pane> --source sdlc:tree --agent sdlc --state
   blocked --message <seat> --seq <n>`. A nonzero exit ends the hook with
   that exit code, before any other call.
2. `herdr notification show "waiting on a seat" --body <seat> --sound
   request`. A nonzero exit does not stop the hook; it makes the final exit
   1.
3. Once a second: `herdr pane read <pane> --source visible`. The pane's
   first line is the first line of its output that is not blank, stripped
   of surrounding whitespace.
   - It is **this seat's line** when it equals the waiting line, or when it
     ends in `...` and the waiting line starts with the text before the
     `...` (the pane cut it to its width) and that text starts with
     `waiting on a seat: `. Keep watching.
   - It is **another seat's line** when it starts with `waiting on a seat:`
     and is not this seat's line. Exit without releasing (0, or 1 when the
     toast failed): that seat's hook owns the flag.
   - Anything else, or a read that exits nonzero, is **no seat**. Two
     readings in a row of no seat end the watch; one alone does not, since
     a read can land mid-redraw.
4. When the watch ends on no seat: `herdr pane release-agent <pane>
   --source sdlc:tree --agent sdlc --seq <n>`, then exit (0, or 1 when the
   toast failed; a failed release also makes it 1).

`--seq` is the current time in milliseconds, raised so that each call's
value is greater than the previous call's from the same process.

**Ctrl-C.** A `KeyboardInterrupt` at any point after the report releases
the flag (call 4) and exits 0.

**For tests.** The module defines

    main(environ, run, sleep, clock) -> int

`environ` is a mapping like `os.environ`. `run(argv)` runs one command
(`argv[0]` is the herdr binary) and returns `(exit_code, stdout)`.
`sleep(seconds)` waits; the hook calls `sleep(1)` before each read.
`clock()` returns the current time in seconds, as `time.time` does. Run as
a script, the module calls `main(os.environ, <subprocess runner>,
time.sleep, time.time)` and exits with its result; the runner decodes
output as UTF-8 with errors replaced and returns exit 127 when the binary
cannot start.
