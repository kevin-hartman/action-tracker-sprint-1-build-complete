# action-tracker – sprint 1 build-complete snapshot

## What this is

A **ready-to-run snapshot** of action-tracker, a small meeting action tracker. Team members
record the action items that come out of a meeting; each action has exactly one owner, a due
date, and a status (open, in progress, done), so team leads and members can see who owns what
after each meeting. It is a local demo app with fictional data and no login: a React
single-page client on a Python/FastAPI JSON API over Lakebase Postgres, with an imported,
deliberately imperfect history (unassigned actions, actions with no due date, owners who have
left) loaded by migration onto every database branch.

It's built with **[Consort](https://github.com/databricks-solutions/consort)**, a spec-first,
test-driven agent framework for apps on **Lakebase** (Databricks serverless Postgres). Consort
walks each feature through two lanes: a *design* lane (plan → spec → UX → architecture → tests)
and a *build* lane (TDD: RED → GREEN → REFACTOR).

**The purpose of this repo is to skip a whole sprint and go straight to a working app.** All four
sprint-1 features are designed, built, deploy-verified, and merged into `staging` – every story is
implemented and its tests pass against a real Lakebase branch – so you can stand this up as your
own project and immediately run it, explore the code, replay the sprint in the dashboard, or carry
on with sprint 2.

## Where we are

Sprint 1 is **build-complete and merged to `staging`**.

> **Branch state – merged to `staging`, not yet promoted to `main`.** The sprint-1 software
> (code + tests + design corpus) lives on `staging`; each feature was promoted
> `feature-* → staging` by its own PR (#1–#4) and the feature branches are retired. `main`
> carries only the trunk scaffold. The `staging → main` promotion to production is still ahead
> of you.

- **Planning:** sprint `sprint-1` is complete and locked. Intake (product overview, NFRs,
  Linear-inspired design brief + design guide + IA) is approved, and the F1–F7 backlog is
  proposed and sized (`.consort/planning/`).
- **Sprint 1 – delivered** (`.consort/sprints/sprint-1/delivered.json`):
  - **F1-meetings** – create a meeting (title + date), list meetings, open one to see its actions
    (`S1-create-meeting`, `S2-list-meetings`, `S3-open-meeting`)
  - **F2-action-items** – add action items to a meeting with exactly one owner (picked from the
    people in the data) and a required, valid due date (`S1-create-action-item`,
    `S2-add-item-from-meeting-page`)
  - **F3-status** – change an item's status between open, in progress and done, in any direction
    (`S1-set-status-api`, `S2-set-status-ui`)
  - **F4-edit** – edit an item and reassign its owner, rejecting invalid edits
    (`S1-edit-item-details`, `S2-reassign-owner`, `S3-reject-invalid-edit`)
- **Next up – sprint 2:** F5-priority, F6-overdue, F7-owner-cleanup. The snapshot is parked at the
  start of sprint-2 planning (its `next.json` shows `dispatch spec-author for propose`).
- **Dashboard replay:** the whole sprint-1 run is captured on `staging` – the planning timeline
  (`agent-log.jsonl`, `turns/`, `next.json`) plus each feature lane's mirrored timeline and
  per-test captures (`.consort/lanes/<feature>/`, `.consort/parallel/lanes.json`) – so a fresh
  clone can replay every lane's RED→GREEN→REFACTOR cycle, including each test's retrieved/stored
  rows, in the Consort dashboard before running anything.

## How to use it – stand up a working app

**Prerequisite:** Consort is installed, your environment is prepped, and access to a Lakebase
profile is ready to go. If you haven't set that up yet, run:

```bash
bash <(curl -sL https://tinyurl.com/consort-bootstrap)
```

If you need Lakebase, you can try it on [Free Edition](https://login.databricks.com/signup?intent=SIGN_UP&provider=DB_FREE_TIER).

### 1. Clone it down

```bash
git clone https://github.com/kevin-hartman/action-tracker-sprint-1-build-complete.git
cd action-tracker-sprint-1-build-complete
git checkout staging
(cd client && npm install)
```

`staging` is the branch carrying the delivered sprint-1 features (code + tests + design corpus +
run records); the last line installs the UI client dependencies.

### 2. Stand it up as *your* project

Run the setup script, replacing `my-action-tracker` with your own project name (kebab-case):

```bash
./setup.sh my-action-tracker
```

It creates a fresh Lakebase project, re-attaches git to a new repo of your name, regenerates
`.env` against your workspace, and leaves you on `staging` with its paired Lakebase branch ready
(there is no in-flight feature branch in this snapshot). If you hit a snag, read the
[runbook](RUNBOOK-rehydrate-as-new-project.md) and share it with a Claude session to resolve.

### 3. Run it (and resume the workflow)

The sprint-1 code is already written and its migrations (schema + the fictional history) are
ready, so you can run the app straight away:

```bash
./scripts/run-dev.sh
```

It migrates the branch database and starts the backend and the client, and prints the URLs.
To pick the Consort workflow back up where sprint 1 left off:

```
/consort:start
```

It resumes at sprint-2 planning – the Spec Author proposes the sprint from the approved intake,
then the backlog and plan gates stop for you. Open the Consort dashboard to replay sprint 1 –
every lane's TDD timeline and each test's captured table state are shipped in this snapshot.

### 4. Go forward: promote sprint 1 to production, then build sprint 2

Sprint 1 is on `staging` but not on `main`. Promoting it is a **pull request + CI + merge**
against the paired Lakebase branch – not a local `git merge`:

1. **Open the promote PR (`staging → main`).** Use the Lakebase SCM extension's branch/PR view, or
   `./scripts/lk lakebase-scm-prepare-pr`. The per-PR CI (`.github/workflows/pr.yml`) runs the full
   test suite against the paired Lakebase branch.
2. **Merge to promote.** Merge the PR (the SCM view, or `./scripts/lk lakebase-scm-merge`). The
   release-on-merge workflow (`.github/workflows/merge.yml`) takes a pre-migration snapshot,
   migrates the `production` Lakebase branch, verifies the schema, and cleans up.

Sprint 2 (F5–F7) runs through `/consort:start` the same way sprint 1 did: each feature in its own
lane (a git worktree with its paired Lakebase branch), stopping at each HITL gate for your
approval, and promoting `feature-* → staging` as it is delivered.
