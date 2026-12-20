---
name: sdlc-flow-restart
description: The Restart flow of /sdlc execute - a stopped run takes the user's answer, an abandoned run takes the user's word, a wrapped run takes none, and each starts again at its task, in a fresh session.
---

<purpose>
The Restart flow of the `/sdlc` skill: a run of `/sdlc execute {contract} {unit}`
that stopped, was left abandoned or was left wrapped, starts again here. Loaded by
{skill-dir}/flows/execute.md at E2, when the JSON line of `task.py restart`
holds `state` as `stopped`, `abandoned` or `wrapped`; its constraints bind here.
{skill-dir} is the directory holding SKILL.md, and {contract}, {unit},
{scratch}, {model}, {effort} and {answer} are as E2 holds them. A restart
reads only the unit's run folder, the progress records and the branch, never
a turn of the stopped session; the values the earlier tasks kept stand in
that folder. The earlier tasks and steps stay done.
</purpose>

<instructions>
R1. HOLD the JSON line of E2 as {stop}, and its `task` as {task}, `operator` as {operator}, `round` as {n}, `kind` as {kind}, `text` as {text} and `kept` as {kept}, and `progress` as {progress}.
    When `state` is `abandoned`, SHOW each entry of `progress` on its own line, then SHOW:
        Execution was abandoned: {contract} unit {unit}, task {task}, round {n}. Restart at {task}?
    The word comes from `--answer` first, else from chat, as R2 reads the answer.
    A headless session with no `--answer` ends its turn at the question, starting nothing; the run folder and the task file stay.
    A reply that says yes restarts; any other reply is no.
    On no, SHOW:
        Execution did not restart: {contract} unit {unit} stays abandoned at {task}.
    Then STOP, with no PR. No `--go` runs and nothing is removed.
    On yes, HOLD {answer} as `null`: E2 holds the raw `--answer` text, and no member takes an answer on an abandoned run. R1 runs no command. Go on to R4, R5 and R6; R2 and R3 are for a stopped run.
    When `state` is `wrapped`, SHOW each entry of `progress` on its own line, then SHOW:
        Execution restarted after a planned wrap: {contract} unit {unit}, task {task}, round {n}.
    Then HOLD {answer} as `null`: a wrapped run takes no answer. R1 asks nothing and runs no command. Go on to R4, R5 and R6; R2 and R3 are for a stopped run.
R2. SHOW each entry of `progress` on its own line, then SHOW:
    Execution stopped: {contract} unit {unit}, task {task}, round {n} of 3: {text}. Your answer?
    The user's answer comes from `--answer` first, else from chat. A headless session ends its turn at that question, and the user launches `/sdlc execute` again with `--answer`.

R3. HOLD the answer as {reply}, and {answer} as {"stopped": "{text}", "reply": "{reply}"}, each value quoted as {reasons} is in E2. The members get it through `"answer": {answer}`, and only the member of the task that stopped: once that task passes, HOLD {answer} as `null`.
    For a stop of kind `fail`, {task} is `write-tests` or `green`, and the member of {task} (QA at E3, the Developer at E6) takes the answer, not {operator}, the verifier or receipts whose FAIL was the third.
    Only a stop of kind `fail` asks it, after the answer.
    SHOW:
        Is that answer enough to give {task} three fresh rounds?
    An interactive session asks in chat.
    `--enough` answers yes. It is read from the invocation as `--answer` is in R2.
    A headless session with no `--enough` ends its turn at that question, starting nothing, and the stop record stays.
    `--enough` on a stop of another kind is unused.

On no, SHOW:
    Execution did not restart: {contract} unit {unit} stays stopped at {task}. The design may need revisiting.
Then STOP, with no PR: a stop of kind `fail` ruled not enough restarts nothing. No `--go` runs and the stop record stays.

R4. RUN `python {skill-dir}/../../workflows/tools/task.py restart --unit {contract}/{unit} --go --scratch {scratch}`, one Bash call, for a stop of any kind but `fail`, for an abandoned run and for a wrapped run, never `--fresh`. It removes the stop record and a leftover task file of this unit, and writes the kept draft test file under {scratch}/draft.
    On yes, RUN `python {skill-dir}/../../workflows/tools/task.py restart --unit {contract}/{unit} --go --fresh --scratch {scratch}`, one Bash call. It does the same, and clears the failed rounds of the channel of {task}. HOLD {reasons} as `[]` so the member's reasons start empty (round 1); the FAIL reasons ride in the answer's `stopped` value as R3 builds it.

R5. HOLD the values {kept} holds, under the flow's names. `draft` is {draft}: its `test_file` is {testFile} and its `interface` is {note}; `draft-file` is the copy of the draft now at {scratch}/draft/{testFile}. `receipts` is {receipts} and `commit` is {sha}. A key {kept} lacks is not kept yet, and its step runs when it comes.
    READ {gitdir}/sdlc-run/{contract}/{unit}/run.json and HOLD its `base` as {base} for E5.

R6. Continue at the step of {task}, with the round `task.py start` prints there. No earlier task and no earlier step runs again:
    write-tests: E3
    approve-tests: E4
    prove-red: E5
    green: E6
    approve-commit: E7
    commit: E8
    two-key: E9
    Then each later step runs as execute.md says. When {task} is `approve-commit` (receipts) or `commit` (orchestrator), the task has no member: SHOW the answer, then RUN the command of its step by the answer.
    On an abandoned run there is no answer to show, nor on a wrapped run: the step runs as execute.md says.
</instructions>
