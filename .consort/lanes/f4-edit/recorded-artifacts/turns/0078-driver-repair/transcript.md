# driver-repair (driver) – sonnet

## Prompt

```
REPAIR a driver-fixable regression in AC AC2-invalid-owner-field-message (story S3-reject-invalid-edit). The honest-GREEN verify against the running app FAILED and it was diagnosed (by the Navigator, or deterministically by a gate such as contract-clean) as a genuine regression in the code, NOT a superseded test:
  DIAGNOSIS: Test-authoring defect in client/tests/e2e/reject-departed-owner.spec.ts (@T62), app is correct: the /api/people page.route handler stays installed through page.reload(); the reloaded page re-requests /api/people, the handler's route.fetch() is still in flight when the test ends, raising 'route.fetch: Test ended' as a worker-level error that aborts the worker so T58 (reject-invalid-due-date.spec.ts) did not run.
  FIX: In client/tests/e2e/reject-departed-owner.spec.ts insert 'await page.unrouteAll({ behavior: "ignoreErrors" });' immediately before 'await page.reload();' (line 26), so the post-reload verification reads the real people list and no route callback outlives the test. Change nothing else; no app code change.
Apply that fix to the PRODUCTION code. Do NOT edit prior tests to force this regression green, fix the code. (EXCEPTION: if a SUPERSEDED TESTS directive follows below, the Navigator flagged those specific prior tests as encoding obsolete behavior, refactor ONLY those alongside this fix – often the regression is collateral from a superseded test erroring on a shared session, so both must land in this one turn.) Keep the AC's own tests green. This is your ONE repair attempt: if the verify still fails after it, the orchestration escalates to a human with the diagnosis.

SUPERSEDED TESTS: this AC (AC2-invalid-owner-field-message) supersedes behavior encoded in PRIOR tests — the Navigator's flagged set UNIONED with the deterministic dropped-column sweep + request-field reconciliation (Test-authoring fix (the app is correct; edit ONLY these test files, per the repair directive): In client/tests/e2e/reject-departed-owner.spec.ts insert 'await page.unrouteAll({ behavior: "ignoreErrors" });' immediately before 'await page.reload();' (line 26), so the post-reload verification reads the real people list and no route callback outlives the test. Change nothing else; no app code change.). The latest AC wins. Refactor ALL of these (and ONLY these) to the new behavior in ONE pass, alongside the production code, so the honest-GREEN verify holds — do them together, do NOT leave any for a later round:
  - client/tests/e2e/reject-departed-owner.spec.ts
Do NOT touch any other test; an UNflagged failing test is a genuine regression that must stay red and escalate. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Read {"file_path":"<PROJECT_ROOT>/client/tests/e2e/reject-departed-owner.spec.ts"}
- Edit {"replace_all":false,"file_path":"<PROJECT_ROOT>/client/tests/e2e/reject-departed-owner.spec.ts","old_string":"  await page.reload();","new_string":"  await page.unrouteAll({ behavior: \"ignoreErrors\" });\n  await page.reload();"}

## Final reasoning

I added `await page.unrouteAll({ behavior: "ignoreErrors" });` before `await page.reload();` in `reject-departed-owner.spec.ts`. That is the only change. I haven't run the Playwright spec.
