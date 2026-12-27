# driver-repair (driver) – sonnet

## Prompt

```
REPAIR a driver-fixable regression in AC AC1-open-meeting-shows-actions (story S3-open-meeting). The honest-GREEN verify against the running app FAILED and it was diagnosed (by the Navigator, or deterministically by a gate such as contract-clean) as a genuine regression in the code, NOT a superseded test:
  DIAGNOSIS: App is correct; the only failure is the deterministic test-smell gate (schema-unsatisfiable-ref) on tests/test_open_meeting_fitness.py:150. The SQL 'due_date IS NOT DISTINCT FROM CAST(:d AS date)' is valid (action_items exists), but the gate's 'FROM <ident>' scanner reads 'FROM CAST' as a reference to a table named 'cast'. Surgical test-file edit removes the false table token without changing what T51 asserts.
  FIX: In tests/test_open_meeting_fitness.py _present(): replace 'due_date IS NOT DISTINCT FROM CAST(:d AS date)' with 'due_date IS NOT DISTINCT FROM :d' and type the bind instead, i.e. build the statement as sa.text(...).bindparams(sa.bindparam('d', type_=sa.Date)) (keep the same params dict; also leave 'owner_id IS NOT DISTINCT FROM :o' as is). Change ONLY this test helper; no app code changes, no assertion changes.
Apply that fix to the PRODUCTION code. Do NOT edit prior tests to force this regression green, fix the code. (EXCEPTION: if a SUPERSEDED TESTS directive follows below, the Navigator flagged those specific prior tests as encoding obsolete behavior, refactor ONLY those alongside this fix – often the regression is collateral from a superseded test erroring on a shared session, so both must land in this one turn.) Keep the AC's own tests green. This is your ONE repair attempt: if the verify still fails after it, the orchestration escalates to a human with the diagnosis.

SUPERSEDED TESTS: this AC (AC1-open-meeting-shows-actions) supersedes behavior encoded in PRIOR tests — the Navigator's flagged set UNIONED with the deterministic dropped-column sweep + request-field reconciliation (Test-authoring fix (the app is correct; edit ONLY these test files, per the repair directive): In tests/test_open_meeting_fitness.py _present(): replace 'due_date IS NOT DISTINCT FROM CAST(:d AS date)' with 'due_date IS NOT DISTINCT FROM :d' and type the bind instead, i.e. build the statement as sa.text(...).bindparams(sa.bindparam('d', type_=sa.Date)) (keep the same params dict; also leave 'owner_id IS NOT DISTINCT FROM :o' as is). Change ONLY this test helper; no app code changes, no assertion changes.). The latest AC wins. Refactor ALL of these (and ONLY these) to the new behavior in ONE pass, alongside the production code, so the honest-GREEN verify holds — do them together, do NOT leave any for a later round:
  - tests/test_open_meeting_fitness.py
Do NOT touch any other test; an UNflagged failing test is a genuine regression that must stay red and escalate. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"grep -n \"CAST\\|def _present\" -B3 -A12 tests/test_open_meeting_fitness.py | sed -n 1,60p","description":"Inspect _present helper in fitness test"}
- Bash {"command":"python3 - <<'E'\np='tests/test_open_meeting_fitness.py'\ns=open(p).read()\ns=s.replace(\"IS NOT DISTINCT FROM CAST(:d AS date) AND status=:s\\\"\\n        ),\",\"IS NOT DISTINCT FROM :d AND status=:s\\\"\\n        ).bindparams(sa.bindparam(\\\"d\\\", type_=sa.Date)),\")\nopen(p,'w').write(s)\nE\nsed -n 146,153p tests/test_open_meeting_fitness.py","description":"Apply typed bind fix to test helper"}

## Final reasoning

I changed `_present()` in `tests/test_open_meeting_fitness.py` so it no longer uses `CAST(:d AS date)`. The statement now compares `due_date IS NOT DISTINCT FROM :d`, and the bind is typed with `.bindparams(sa.bindparam("d", type_=sa.Date))`. I haven't run the tests or the gate.

The params dict and the assertions are unchanged, and I touched no app code. If `due_date` comes through as a string, check it on Postgres. Only the Postgres driver is assumed to pass it through as-is.
