# SDLC gates - sdlc_development_kit

> Gate spine of the [SDLC Kit](https://github.com/JJandDjango/sdlc-kit) - spec-first gates plus
> static enforcement for agent-driven development.
> Initialized 2026-07-28 (brownfield, stack: python).

## Contract flow (live)

- A task enters development only through a ready contract:
  `specs/<task-id>/contract.yaml`, **immutable to implementers**.
- Author one via `/sdlc intake` (agent-driven), or scaffold with
  `python -m taskcontract new <task-id>` and fill by hand.
- The gate: `python -m taskcontract validate specs/<task-id>/contract.yaml --profile ready`
- CI re-validates every contract on push (`.github/workflows/sdlc.yml`).

## Gate status

| Gate | What it checks here | Status |
|---|---|---|
| G0 planning/intake | contract exists and validates `ready` | 🟢 CI backstop live; venue live once `/sdlc intake` is in use |
| G1 requirements/spec | boundary schemas lint clean, hard cores model-check, a named person signs the review | 🟢 live here since kit 0.20.0: `/sdlc g1` is the venue, and `progress` refuses a task until G1 passes |
| G2 design/architecture | the design is reviewed, its boundaries and baselines stand, and each unit is proven red before its code | 🟢 live here since kit 0.28.0: `/sdlc g2` is the venue, and `progress` refuses a task until the design passes |
| G3-G10 + PL-DOC + PL-PIPE | see the kit registry | 🔴 aspirational - enforcement lands via the kit's activation program |

Registry and per-gate deep pages: https://github.com/JJandDjango/sdlc-kit/blob/main/docs/gates.md

## Local surfaces

- `.sdlc/config.yaml` - adoption, stack, kit ref, active gates
- `.sdlc/clocks.yaml` - numeric gate parameters (placeholders until calibrated)
- `.sdlc/reds.yaml` - standing-red ledger: every accepted red carries an entry
- `specs/` - the protected root (see `specs/README.md`)
