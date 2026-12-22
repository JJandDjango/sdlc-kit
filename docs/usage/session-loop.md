### The session loop: `/sdlc loop on` 🟢

> 🟢 **Shipped** (kit 0.25.0, contracts `specs/session-loop/`, units l1 to
> l4, `session-loop-sidebar`, units sb1 to sb3, and `launcher-finds-pane`,
> units lf1 to lf4; design
> [session-loop.design.md](../features/session-loop.design.md);
> [ADR 0043](../../decisions/0043-the-herdr-tools-ship-in-the-kits-opt-in-herdr-folder.md)).
> 🟢 shipped, 🟡 built, not verified.

A session in a loop wraps itself, and a launcher in another pane restarts
it with `/clear` and `/sdlc:resume-session`, until the work needs you. Turn it
on in the session, then start the launcher in a pane of your own
([herdr](../../herdr/README.md), opt-in; the kit never needs it):

```
> /sdlc loop on
session loop on; a launcher may now restart this repo's sessions

PS> python E:\sdlc_development_kit\herdr\herdr_loop.py w9:p1
herdr-loop: watching pane w9:p1 (E:\sdlc_development_kit)

> /sdlc loop off
session loop off
```

🟢 **On and off.** `/sdlc loop on` writes `loop.json` in
`{git folder}/sdlc-loop/`; the loop is on while it exists. `/sdlc loop off`
removes it and writes `off.json`, and the launcher then ends with
`herdr-loop: the session loop is off`. `/sdlc loop on` removes `off.json`.
No wrap and no automatic stop writes it. None of the loop's files is ever
tracked.

🟡 **The launcher starts itself.** With no pane to name, the launcher reads the
one Claude pane of its repo, and follows Claude to another pane within 5
minutes ([herdr/README.md](../../herdr/README.md), Follow). The start,
`herdr/herdr_start.py`, runs the launcher in the repo's own `sdlc-loop` tab,
the one it ran in before, when that tab is free, else in a new tab, without
taking the focus, and names the session's pane to it. Of two starts at once,
one starts the launcher and the other prints nothing (except that two which
clear one old lock at the same moment, or two either side of a large clock
change, the machine's clock set by more than 60 seconds, can both start
one). Two
things call it: the kit's `/sdlc:resume-session`, and `loop: start:` in
`.sdlc/config.yaml`, which `/sdlc loop on` runs after its own line. The lines
the session shows:

```
> /sdlc loop on
session loop on; a launcher may now restart this repo's sessions
herdr-loop: launcher started in tab w9:t4, watching pane w9:pW

> /sdlc:resume-session        (after /sdlc loop off)
session loop on; a launcher may now restart this repo's sessions
herdr-loop: launcher started in tab w9:t4, watching pane w9:pW
```

With a launcher alive the start prints no line of its own. In a repo where no
loop has run, `/sdlc:resume-session` turns the loop on (it runs the start with
`--resume`), and the start with no option prints nothing.
`/sdlc:resume-session no-loop` keeps a loop that is off off for that resume
(`--resume --no-loop`). The start always exits 0, and `/sdlc loop on` exits 0
when its start command fails or runs past 30 seconds, with one `loop start
failed` line.

🟢 **A fresh session knows.** While the loop is on, each session starts
with: `A session loop is on in this repo, and the user may be away. Every question to the user is a stop: first run the stop rule (L3) in {plugin}/skills/sdlc/flows/loop.md, then ask in a plain message, never by AskUserQuestion. Follow the same file at every wrap. Run loop.py as python {plugin}/workflows/tools/loop.py.`

🟢 **A stop that needs you.** The session files a `needs-ruling` issue
holding its question, sets a 55-minute timer, sends a notice, and ends its
turn on the question, asked in a plain message: while the loop is on, an
AskUserQuestion dialog is refused and turned back to this stop. With no `needs-ruling` label in the repo it says
`run: gh label create needs-ruling` and stops as an ordinary stop.

🟢 **Your reply.** Answer in the session, never on the issue: your next
message deletes the timer, closes the issue with `answered in the
session`, and the session goes on. It runs no wrap.

🟢 **No reply.** When the timer runs out, the session wraps itself. Its
closing message asks nothing; the issue stays open, and your next
session's `/cairn status` lists it under Waiting on you. The loop stays
off until you turn it on again.

🟢 **The wrap.** The wrap commits, pushes, marks a unit run in flight with
`task.py wrap`, then writes its sentinel last; with the commit not on the
remote it writes none. With Next empty it files one `Pick the next
deliverable` issue and the loop stops (l1).

🟢 **The restart and the stops.** The launcher restarts the pane within 60
seconds of a `continue` sentinel, and types nothing on any other. Two
sessions in a row that end where they started, Claude gone from the pane,
or 60 minutes with no change stop the loop with one issue
([herdr/README.md](../../herdr/README.md), l2 and l3).

🟡 **The sidebar.** With the launcher running, herdr's sidebar shows the loop
on the pane's entry: the position of the last wrap, `strikes {N}`, and a
status line. While a stop waits for you, the status reads `waiting {N}m
left`, the minutes before the session wraps itself; your reply clears it. A
stop that ends the loop shows its reason until the loop is on again:
`stopped: two strikes`, `stopped: session exited`, `stopped: no change 60m`,
`stopped: self-wrap` or `stopped: Next empty`. A pane whose Claude has gone
has no entry, so `stopped: session exited` shows on the pane's space too.
`/sdlc loop off` clears the pane's three tokens when a launcher is running;
the space's `stopped: session exited` stays until a launcher starts again.
The rows to add to the herdr config are in
[herdr/README.md](../../herdr/README.md); the kit never writes that config.
