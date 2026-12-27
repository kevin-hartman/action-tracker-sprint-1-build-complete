# driver (driver) – opus

## Prompt

```
Make ALL of story S1-edit-item-details's failing tests GREEN in one pass (simplest honest code); implement until every one of the story's tests passes, then run the story's tests once. UI track is ON: the UI must adhere to the project design guide at <PROJECT_ROOT>/.consort/design/design-guide.md (+ the design-guide.json tokens). Build to it. RUBRIC (pre-extracted; judge against THIS) :: layers=E2E, API | required NFRs, NFR1-edit-write-validation; NFR2-history-preserved; NFR6-performance; NFR11-atomic-edit-save | request contracts (build validation FROM these), EP1-edit-action (PUT /api/actions/{action_id}): required {title, status}, optional {owner_id, due_date} | design-token groups, app_name, typography, colors, spacing, radius, shadows, breakpoints, motion, components. The rubric above is pre-extracted from <PROJECT_ROOT>/.consort/features/F4-edit/architecture.md, <PROJECT_ROOT>/.consort/nfrs.md, and <PROJECT_ROOT>/.consort/design/design-guide.md, open those full files ONLY if you need more detail than it carries (do not re-read them by default). LAYOUT (place/judge code at THESE paths, do not scan for them) :: boundary=app/routes (react) | service=app/services | repository=app/repositories | models=app/models | infrastructure=app/database.py. RUN/REACHABILITY :: python project – source under app/. To confirm the app boots or is reachable, run `uv run uvicorn app.main:app` and GET the health path over HTTP. Reachability is an HTTP response, never just an import succeeding. TESTS :: this story's behavior tests are under tests/step_defs/ (one file per story). Iterate against the single failing test while fixing; the honest-GREEN full run is the authoritative verify. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"ls tests/step_defs/ app app/* client/src client/src/* 2>/dev/null; ls .consort/cycles/F4-edit/ 2>/dev/null; cat tests/step_defs/*S1*edit* 2>/dev/null | head -300","description":"Survey story tests and app layout"}
- Bash {"command":"ls -R .consort/cycles/F4-edit/; git status --short; grep -rl \"edit\" tests/ --include=*.py --include=*.feature | grep -v pycache","description":"Locate story S1 test files and cycle plan"}
- Bash {"command":"cat .consort/features/F4-edit/stories/S1-edit-item-details/test-list-per-story.json; cat .consort/cycles/F4-edit/S1-edit-item-details/*/cycle-001.json; cat tests/test_edit_imported_action.py; git log --oneline | head -5","description":"Read test list, cycles, and new test"}
- Bash {"command":"uv run pytest tests/test_edit_imported_action.py -q 2>&1 | tail -30","description":"Run AC3 API tests","timeout":300000}
- Bash {"command":"./scripts/lk consort-response-formatter --role driver --feature F4-edit --story S1-edit-item-details 2>&1 | tail -8; ./scripts/lk consort-log --role driver --feature F4-edit --cycle cycle-001 --level info --event reasoning --message \"AC3 tests T19-T30 already pass against the PUT /api/actions/{id} route/service/repository built in AC2; no code change needed (born green).\" 2>&1 | tail -2","description":"Run layering/ux self-check and log reasoning","timeout":300000}

## Final reasoning

All 12 AC3 tests (T19–T30) in `tests/test_edit_imported_action.py` already pass, so I changed no code. The edit endpoint (`PUT /api/actions/{id}`) built for AC2 already handles them. The driver layering and UX self-check passed. I only ran this story's tests; the full suite is left to the orchestration's verify.
