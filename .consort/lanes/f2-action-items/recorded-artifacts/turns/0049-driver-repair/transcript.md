# driver-repair (driver) – sonnet

## Prompt

```
REPAIR a driver-fixable regression in AC AC3-reject-bad-owner (story S1-create-action-item). The honest-GREEN verify against the running app FAILED and it was diagnosed (by the Navigator, or deterministically by a gate such as contract-clean) as a genuine regression in the code, NOT a superseded test:
  DIAGNOSIS: Test-authoring defect, not an app regression: in tests/test_create_action_fitness.py _never_written() calls payload(pid, **body_over); payload's first positional parameter is named owner_id, so body_over={'owner_id': ...} (T42) passes owner_id twice -> TypeError before any request is sent. The app is not exercised. The patch(SVC_ADD) is the permitted reject-before-DB spy (asserted not called), and the migration-creator-uniqueness flag is a false positive (_history_actions keys on a HISTORY_ACTIONS module attribute, not a table-name substring) - neither needs changing.
  FIX: Edit ONLY tests/test_create_action_fitness.py, function _never_written: replace 'body = payload(pid, **body_over)' with 'over = dict(body_over); body = payload(over.pop("owner_id", pid), **over)'. This lets T42 override/omit owner_id (Ellipsis is stripped by payload) while T46/T48/T59 keep the real pid. Change nothing else (keep the patch(SVC_ADD) not-called spy and all assertions).
Apply that fix to the PRODUCTION code. Do NOT edit prior tests to force this regression green, fix the code. (EXCEPTION: if a SUPERSEDED TESTS directive follows below, the Navigator flagged those specific prior tests as encoding obsolete behavior, refactor ONLY those alongside this fix – often the regression is collateral from a superseded test erroring on a shared session, so both must land in this one turn.) Keep the AC's own tests green. This is your ONE repair attempt: if the verify still fails after it, the orchestration escalates to a human with the diagnosis.

SUPERSEDED TESTS: this AC (AC3-reject-bad-owner) supersedes behavior encoded in PRIOR tests — the Navigator's flagged set UNIONED with the deterministic dropped-column sweep + request-field reconciliation (Test-authoring fix (the app is correct; edit ONLY these test files, per the repair directive): Edit ONLY tests/test_create_action_fitness.py, function _never_written: replace 'body = payload(pid, **body_over)' with 'over = dict(body_over); body = payload(over.pop("owner_id", pid), **over)'. This lets T42 override/omit owner_id (Ellipsis is stripped by payload) while T46/T48/T59 keep the real pid. Change nothing else (keep the patch(SVC_ADD) not-called spy and all assertions).). The latest AC wins. Refactor ALL of these (and ONLY these) to the new behavior in ONE pass, alongside the production code, so the honest-GREEN verify holds — do them together, do NOT leave any for a later round:
  - tests/test_create_action_fitness.py
Do NOT touch any other test; an UNflagged failing test is a genuine regression that must stay red and escalate. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"grep -n \"payload(pid, \\*\\*body_over)\" tests/test_create_action_fitness.py","description":"Locate line to fix"}
- Edit {"replace_all":false,"file_path":"<PROJECT_ROOT>/tests/test_create_action_fitness.py","old_string":"    body = payload(pid, **body_over)","new_string":"    over = dict(body_over)\n    body = payload(over.pop(\"owner_id\", pid), **over)"}

## Final reasoning

I fixed `_never_written` in `tests/test_create_action_fitness.py`, but I haven't run any tests, so it's unconfirmed.

The call now pops `owner_id` out of `body_over` before building the payload, so T42 can override or omit it without the duplicate-argument `TypeError`. T46, T48 and T59 still get the real `pid`. I changed nothing else.
