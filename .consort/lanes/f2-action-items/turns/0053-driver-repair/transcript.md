# driver-repair (driver) – sonnet

## Prompt

```
REPAIR a driver-fixable regression in AC AC3-reject-bad-owner (story S1-create-action-item). The honest-GREEN verify against the running app FAILED and it was diagnosed (by the Navigator, or deterministically by a gate such as contract-clean) as a genuine regression in the code, NOT a superseded test:
  DIAGNOSIS: Test-authoring smell, not an app defect: tests/test_create_action_fitness.py:40 _never_written uses patch(SVC_ADD) as a reject-before-DB spy, which is the ONE permitted mock, but its add.assert_not_called() sits outside the with-block after other assertions (line 44), so the backend-test-mock detector does not recognize it as a never-called spy and flags it as a happy-path mock. The unused MagicMock import also reads as a mock stand-in. App code is correct.
  FIX: In tests/test_create_action_fitness.py only (no app change, no assertion weakened): (1) in _never_written, move the spy assertion INSIDE the with-block directly after the call: 'with patch(SVC_ADD) as add:' / 'r = post(client, mid, body)' / 'add.assert_not_called()' then keep the 422 / field-in-errors / rows_for(mid) == [] assertions after the block; (2) remove MagicMock from the 'from unittest.mock import MagicMock, patch' line (import only patch). Leave every other test unchanged.
Apply that fix to the PRODUCTION code. Do NOT edit prior tests to force this regression green, fix the code. (EXCEPTION: if a SUPERSEDED TESTS directive follows below, the Navigator flagged those specific prior tests as encoding obsolete behavior, refactor ONLY those alongside this fix – often the regression is collateral from a superseded test erroring on a shared session, so both must land in this one turn.) Keep the AC's own tests green. This is your ONE repair attempt: if the verify still fails after it, the orchestration escalates to a human with the diagnosis.

SUPERSEDED TESTS: this AC (AC3-reject-bad-owner) supersedes behavior encoded in PRIOR tests — the Navigator's flagged set UNIONED with the deterministic dropped-column sweep + request-field reconciliation (Test-authoring fix (the app is correct; edit ONLY these test files, per the repair directive): In tests/test_create_action_fitness.py only (no app change, no assertion weakened): (1) in _never_written, move the spy assertion INSIDE the with-block directly after the call: 'with patch(SVC_ADD) as add:' / 'r = post(client, mid, body)' / 'add.assert_not_called()' then keep the 422 / field-in-errors / rows_for(mid) == [] assertions after the block; (2) remove MagicMock from the 'from unittest.mock import MagicMock, patch' line (import only patch). Leave every other test unchanged.). The latest AC wins. Refactor ALL of these (and ONLY these) to the new behavior in ONE pass, alongside the production code, so the honest-GREEN verify holds — do them together, do NOT leave any for a later round:
  - tests/test_create_action_fitness.py
Do NOT touch any other test; an UNflagged failing test is a genuine regression that must stay red and escalate. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Read {"file_path":"<PROJECT_ROOT>/tests/test_create_action_fitness.py"}
- Edit {"replace_all":false,"file_path":"<PROJECT_ROOT>/tests/test_create_action_fitness.py","old_string":"        r = post(client, mid, body)\n    assert r.status_code == 422, r.text\n    assert field in r.json()[\"errors\"]\n    add.assert_not_called()\n    assert rows_for","new_string":"        r = post(client, mid, body)\n        add.assert_not_called()\n    assert r.status_code == 422, r.text\n    assert field in r.json()[\"errors\"]\n    assert rows_for"}
- Edit {"replace_all":false,"file_path":"<PROJECT_ROOT>/tests/test_create_action_fitness.py","old_string":"import MagicMock, patch","new_string":"import patch"}

## Final reasoning

I edited `tests/test_create_action_fitness.py` and haven't run any tests. In `_never_written`, `add.assert_not_called()` now sits inside the `with patch(SVC_ADD)` block, right after the `post` call. The 422, field-in-errors and `rows_for` assertions follow after the block. I also removed the unused `MagicMock` import. No app code changed.
