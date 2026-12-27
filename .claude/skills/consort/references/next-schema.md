# next.json / `consort-next` schema

The authoritative, strictly read-only "what do I do next?" surface. It is produced from the SAME engine the deterministic drive runs on, so it never disagrees with what the drive would do:

- **On demand**: `consort-next --json`. With no arguments it answers for the whole project (project scope). `--feature <F>` and `--sprint <S>` are the internal per-feature and planning views the drive and its lanes read.
- **Auto-emitted**: the main checkout's `.consort/next.json` is the project snapshot. The drive writes it at every sprint stop and on a killed run. While a sprint drive runs, it also writes it the moment a lane parks for a decision, and when a lane delivers. Each lane's own `next.json` is its feature-scope snapshot.

The contract for an orchestrating agent: **run `consort-next --json`, present its decision options to the human, and run the chosen option's `enact` exactly as given.** Never reverse-engineer the next move from source, and never hand-edit workflow state. `consort-next` is read-only: no model spawn, no writes to workflow artifacts, no actions. Running a chosen option is the caller's job; each option carries its exact command.

## Top-level shape

```ts
interface NextSnapshot {
  scope: "project" | "feature" | "sprint";
  feature?: string;                 // feature scope
  sprint?: string;                  // project + sprint scope: the active sprint
  lanes?: ProjectLane[];            // project scope, once planning is done: one per backlog feature
  drive_running?: boolean;          // project scope: a sprint drive is running now
  state: NextState;
  primary_action: { kind: string; describe: string };  // the single engine next-action
  options: NextOption[];            // the decision MENU (always includes a "hold")
  awaiting_human: boolean;          // a decision is needed (a gate, or accept / discard / revise)
  summary: string;                  // plain-language, TRUTHFUL relay text
  authoritative_playbook_version: string;  // the kit version that produced it
  generated_at: string;             // ISO 8601
}

interface ProjectLane {
  feature: string;
  home: string;                     // the checkout its state lives in (its lane, or the main checkout)
  delivered: boolean;               // merged into its tier
  phase: string | null;             // design | build | complete (every story built + accepted)
  awaiting_human: boolean;
  summary: string;
  options: NextOption[];            // its decisions, ids prefixed with the feature
}

interface NextState {
  coarse_phase: string;             // driver phase: planning | feature | deploy | promote | done | sprint
  derived_phase: string | null;     // feature phase DERIVED from pipeline.json: complete | build | design;
                                     // null in sprint / project scope or when no stories are tracked
  stories: Record<string, string>;  // story id -> status (feature scope)
  open_gates: string[];             // the HITL gate the drive would stop at; project scope prefixes
                                     // each with its feature (F2-stock-adjustment:acceptance)
  blockers: NextBlocker[];          // unresolved escalations pre-empting progress, or []
}

interface NextOption {
  id: string;                       // stable dotted id (acceptance.accept, spec.approve, sprint.drive, hold)
  title: string;                    // short human label
  hil_prompt: string;               // the question to pose to the human
  kind: "action" | "gate" | "noop" | "manual";
  enact: EnactCommand | null;       // exact command; null for noop/manual
  outward_facing?: boolean;         // true => reaches GitHub / merges / deletes: confirm first
  note?: string;                    // extra guidance (e.g. resolve the blocker before resume)
}

interface EnactCommand {
  bin: string;
  args: string[];                   // run as given (`./scripts/lk <bin> <args>`)
  inputs?: { token: string; prompt: string }[];  // values only the human supplies: replace each
                                                  // token in args with their answer to prompt
}

interface NextBlocker {
  source: string;                   // the escalation source
  reason: string;
  story?: string;
  resolver: EnactCommand | null;    // deterministic fix command, when known
  resolver_hint?: string;           // guidance when there is no single command
}
```

Every `enact` runs from the project's main checkout as given. The per-feature commands find the feature's lane themselves. The approver is filled in from the project's `approver` setting or the git identity. The only fill-ins are the declared `inputs`: a reason, what was fixed, which features go in the sprint, and an approver only when none is configured.

## Project scope (`consort-next` with no arguments)

- **Planning** (no committed backlog yet, or the next sprint to plan): the active sprint's planning snapshot, with scope `project`: its decisions (an intake / backlog / plan gate), then the drive options below at the configured cap (the drive that resumes planning carries on into the lanes, so the cap is chosen here), then `hold`.
- **Executing** (planning done): `lanes[]` lists every backlog feature, read from its lane. `options` holds every lane's decisions, ids prefixed with the feature (e.g. `F2-stock-adjustment.acceptance.accept`), then the drive options:
  - `sprint.drive`: `consort-drive --sprint <S> --cap <lanes>`, several features at once. `<lanes>` is a declared input: the human chooses how many (the prompt suggests `build.parallelFeatureLaneCap` and says how many features are left). Offered when 2 or more features are left (or while planning).
  - `sprint.drive-serial`: `consort-drive --sprint <S> --cap 1`, one feature at a time.
  - `sprint.drive-phase`: `consort-drive --sprint <S> --cap <lanes> --only <phase>`, every lane through the lowest phase a feature drives next, then stop. Not offered when that phase is deploy (through deploy is the whole flow).
  - `sprint.drive-proxy`: `consort-drive --sprint <S> --cap <lanes> --human-proxy`, the same drive with the Human Proxy approving every gate (spec, acceptance, deploy, promote). Run only on the human's pick.

  With one feature left, every option is `--cap 1` with no input.   All four are the same command; serial is cap 1.

  A lane's own internal `resume` is never surfaced; the sprint drive owns driving.
- **A drive is running** (`drive_running: true`): decisions are still listed. Record one and the running drive resumes that lane itself, while the other lanes keep running. The drive options are omitted, so a second drive is never started.

## The decision menu per stop (feature scope; prefixed with the feature in project scope)

| Stop | Options (besides `hold`) | Enact |
|---|---|---|
| Acceptance (`accept`) | `acceptance.accept` / `acceptance.discard` / `acceptance.revise` | `consort-pipeline accept\|discard\|revise --feature <F> --story <S> --approver <approver>` (accept owns the experiment git-merge; discard / revise declare `<reason>`) |
| Per-story spec gate (`approve-gate`) | `spec.approve` | `consort-approve-gate --feature <F> --story <S> --approver <approver>` |
| Sprint intake / backlog / plan gate | `intake.approve` / `backlog.commit` / `plan.approve` | `consort-approve-gate --sprint <S> [--gate intake\|backlog] --approver <approver>`; the backlog commit is `consort-sync-backlog --sprint <S> --features <feature-ids>` (declared input) |
| Deploy gate (`approve-deploy-gate`) | `deploy.approve` | `consort-approve-gate --feature <F> --gate deploy --approver <approver>` |
| Promote gate (`approve-promote-gate`) | `promote.approve` (outward-facing) | `consort-approve-gate --feature <F> --gate promote --promote-ref <feature-branch> --approver <approver>` |
| Blocked (`raise-to-hil`) | `resume` (after resolving the blocker) | the blocker's resolver: `consort-resolve-escalation --id <id> --resolution "<what you fixed>"` (declared input) |
| Done | terminal noop (nothing to do) | (none) |

The `<...>` values in this table are illustrative. In a real snapshot, every value is filled in except the declared `inputs`.

## Truthful messaging

`summary` states plainly what is happening.
- A finished feature reads as "complete: every story built, accepted, deployed per story, and merged".
- In project scope, each lane reads as delivered, waiting for your decision, building, designing, or "built and accepted (deploy next)".
- A blocked feature says it is BLOCKED and needs a human, with the blocker and how to resolve it.
