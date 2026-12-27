# driver-green-superseded (driver) – opus

## Prompt

```
Make ALL of story S1-create-action-item's failing tests GREEN in one pass (simplest honest code); implement until every one of the story's tests passes, then run the story's tests once. UI track is ON: the UI must adhere to the project design guide at <PROJECT_ROOT>/.consort/design/design-guide.md (+ the design-guide.json tokens). Build to it. RUBRIC (pre-extracted; judge against THIS) :: layer=API | required NFRs, NFR1-action-write-validation; NFR2-atomic-action-save; NFR3-history-untouched; NFR4-owner-column-unconstrained; NFR7-performance | request contracts (build validation FROM these), EP1-create-action-item (POST /api/meetings/{meeting_id}/actions): required {title, owner_id, due_date}, optional {status}. The rubric above is pre-extracted from <PROJECT_ROOT>/.consort/features/F2-action-items/architecture.md, <PROJECT_ROOT>/.consort/nfrs.md, and <PROJECT_ROOT>/.consort/design/design-guide.md, open those full files ONLY if you need more detail than it carries (do not re-read them by default). LAYOUT (place/judge code at THESE paths, do not scan for them) :: boundary=app/routes (react) | service=app/services | repository=app/repositories | models=app/models | infrastructure=app/database.py. RUN/REACHABILITY :: python project – source under app/. To confirm the app boots or is reachable, run `uv run uvicorn app.main:app` and GET the health path over HTTP. Reachability is an HTTP response, never just an import succeeding. TESTS :: this story's behavior tests are under tests/step_defs/ (one file per story). Iterate against the single failing test while fixing; the honest-GREEN full run is the authoritative verify.

SUPERSEDED TESTS: this AC (AC3-reject-bad-owner) supersedes behavior encoded in PRIOR tests — the Navigator's flagged set UNIONED with the deterministic dropped-column sweep + request-field reconciliation (Test-authoring fix (the app is correct; edit ONLY these test files, per the repair directive): In tests/test_create_action_fitness.py only (no app change, no assertion weakened): (1) in _never_written, move the spy assertion INSIDE the with-block directly after the call: 'with patch(SVC_ADD) as add:' / 'r = post(client, mid, body)' / 'add.assert_not_called()' then keep the 422 / field-in-errors / rows_for(mid) == [] assertions after the block; (2) remove MagicMock from the 'from unittest.mock import MagicMock, patch' line (import only patch). Leave every other test unchanged.). The latest AC wins. Refactor ALL of these (and ONLY these) to the new behavior in ONE pass, alongside the production code, so the honest-GREEN verify holds — do them together, do NOT leave any for a later round:
  - tests/test_create_action_fitness.py
Do NOT touch any other test; an UNflagged failing test is a genuine regression that must stay red and escalate. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"grep -n \"MagicMock\\|_never_written\" -A12 tests/test_create_action_fitness.py | head -60","description":"Inspect the flagged fitness test helper"}
- Bash {"command":"grep -n \"unittest.mock\" tests/test_create_action_fitness.py; uv run pytest tests/test_create_action_fitness.py tests/step_defs -q -k \"action\" 2>&1 | tail -8","description":"Check mock import and run story tests","timeout":300000}

## Final reasoning

The story's tests pass (33 passed). I made no edits: both requested fixes were already in `tests/test_create_action_fitness.py` (the spy check sits inside the `with` block, and only `patch` is imported).
