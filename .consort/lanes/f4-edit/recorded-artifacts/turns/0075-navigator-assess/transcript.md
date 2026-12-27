# navigator-assess (navigator) – opus

## Prompt

```
THE VERIFY'S OWN FAILURE OUTPUT (start HERE – it names the failing test(s) + the root error; do NOT re-run or re-scan the tree to rediscover this). Read the referenced file(s) directly to confirm the cause:
```
y and no action-table for a meeting without actions @T68 1137ms
   ✓ MeetingDetailPage > shows a role=alert error-banner instead of heading and table on an API error @T74 868ms
 ✓ tests/components/MeetingsPage.test.tsx (4 tests) 4556ms
   ✓ MeetingsPage > shows a meeting-row with a meeting-link containing the title @T33 2425ms
   ✓ MeetingsPage > shows the date on the meeting-row @T34 1066ms
   ✓ MeetingsPage > renders error-banner with role=alert when the API is unreachable @T39 525ms
   ✓ MeetingsPage > renders no meeting-list and no meeting-row when the API is unreachable @T40 539ms
 ✓ tests/components/CreateMeetingForm.test.tsx (7 tests) 6103ms
   ✓ CreateMeetingForm > shows toast-success after a valid submit against the real API @T5 2220ms
   ✓ CreateMeetingForm > reports the created meeting to its parent @T6 1003ms
   ✓ CreateMeetingForm > renders meeting-title-error from the real 422 for an empty title @T12 588ms
   ✓ CreateMeetingForm > renders meeting-title-error and no success toast for a whitespace title @T13 595ms
   ✓ CreateMeetingForm > renders meeting-date-error from the real 422 for a missing date @T18 633ms
   ✓ CreateMeetingForm > renders meeting-date-error and no success toast for a non-date value @T19 582ms
   ✓ CreateMeetingForm > shows form-error and toast-error and retains inputs on save failure @T26 480ms
 ✓ tests/components/EditActionForm.reassign-owner.test.tsx (4 tests) 7213ms
   ✓ edit-owner-select > pre-selects the current owner with current people plus Unassigned, no departed @T31 2840ms
   ✓ edit-owner-select > pre-selects Unassigned for an imported null-owner item @T32 1344ms
   ✓ edit-owner-select > offers a departed owner as a pre-selected extra option labeled (departed) @T33 1276ms
   ✓ edit-owner-select > saving a different current owner renders action-owner with the new name @T37 1752ms
 ✓ tests/components/EditActionForm.test.tsx (5 tests) 8643ms
   ✓ EditActionForm > pre-fills edit-title-input with the current title @T1 2955ms
   ✓ EditActionForm > pre-selects the current owner, lists current people plus Unassigned @T2 1329ms
   ✓ EditActionForm > pre-fills due date and status offering open, in progress, done @T3 1273ms
   ✓ EditActionForm > pre-selects Unassigned and leaves due empty for a null owner and null due date @T4 1419ms
   ✓ EditActionForm > hands the server-returned updated title to its callback and shows toast-success @T15 1667ms
 ✓ tests/components/AddActionForm.test.tsx (6 tests) 8672ms
   ✓ AddActionForm > offers a native owner select of current people plus placeholder and a date input @T61 2754ms
   ✓ AddActionForm > does not offer anyone absent from the real people list (departed excluded) @T62 1002ms
   ✓ AddActionForm > hands the created open item to its callback and shows toast-success @T66 1482ms
   ✓ AddActionForm > renders action-owner-error next to the select for the placeholder owner @T70 1263ms
   ✓ AddActionForm > renders action-due-error next to the date input when the due date is cleared @T74 1243ms
   ✓ AddActionForm > shows form-error and toast-error, keeps inputs, adds nothing for a missing meeting @T77 927ms
 ❯ tests/components/EditActionForm.reject-invalid.test.tsx (5 tests | 1 failed) 8896ms
   ✓ reject invalid edit > unparseable due date shows edit-due-error without sending a save @T56 2696ms
   ✓ reject invalid edit > form stays open, save re-enabled, stored action unchanged after invalid due @T57 2040ms
   ✓ reject invalid edit > stale owner id renders edit-owner-error from the real PUT @T60 1431ms
   × reject invalid edit > owner rejection keeps every participant input in place @T61 1271ms
     → default.selectOption is not a function
   ✓ reject invalid edit > a real server-side save failure shows form-error and retains inputs @T64 1457ms

 Test Files  1 failed | 15 passed (16)
      Tests  1 failed | 52 passed (53)
   Start at  03:28:33
   Duration  17.09s (transform 500ms, setup 2.73s, collect 1.67s, tests 67.98s, environment 10.33s, prepare 2.87s)
```

DETERMINISTIC test-authoring smell(s) localized below with the EXACT fix per occurrence. This is NOT a spec-defect and NOT a reason to reopen the story from the test-strategist – the fix is a SURGICAL, in-place edit to the TEST file (e.g. narrow a blanket `except Exception` to the specific error, or drop a pointless best-effort teardown), and the app is correct. Record it as a driver-fixable repair via assess-regression --fix (path (b)) whose fix directive is EXACTLY the per-smell fix below; do NOT recommend consort-reopen-story:
TEST-AUTHORING-SMELL: the test file(s) below carry authoring defects from the issue #199 catalog. The APP code is not the defect – do NOT route a Driver code repair; the test's AUTHOR fixes these in the test (a flaky strict-mode collision / TDZ / unsatisfiable table ref cannot be greened by changing the app):
  [backend-test-mock] tests/test_reject_invalid_edit.py:45  with patch(f"{REPO}.current_owner_name", return_value=None), \
      fix: a backend pytest test replaces the repository/session/service with a unittest.mock stand-in (MagicMock/Mock/create_autospec, patch/patch.object, mocker.patch, monkeypatch.setattr) and exercises a HAPPY path against it. Kit principle: NEVER mock when a real counterpart exists — backend tests run against the REAL paired Lakebase branch. A mocked row lies about the data (e.g. a MagicMock `due_date` breaks the moment later code reads it), so the test passes while the real path is untested. Rewrite it against the real DB: use the project's db/session/client fixtures, create the rows the test needs, call the real service/route, assert on what the DB holds. The ONE allowed mock is a reject-before-DB spy: a mock asserted NEVER called (assert_not_called / call_count == 0) to prove a refused write never reached the database.
  [backend-test-mock] tests/test_reject_invalid_edit.py:60  with patch(f"{REPO}.commit", side_effect=err):
      fix: a backend pytest test replaces the repository/session/service with a unittest.mock stand-in (MagicMock/Mock/create_autospec, patch/patch.object, mocker.patch, monkeypatch.setattr) and exercises a HAPPY path against it. Kit principle: NEVER mock when a real counterpart exists — backend tests run against the REAL paired Lakebase branch. A mocked row lies about the data (e.g. a MagicMock `due_date` breaks the moment later code reads it), so the test passes while the real path is untested. Rewrite it against the real DB: use the project's db/session/client fixtures, create the rows the test needs, call the real service/route, assert on what the DB holds. The ONE allowed mock is a reject-before-DB spy: a mock asserted NEVER called (assert_not_called / call_count == 0) to prove a refused write never reached the database.
  [component-test-mock] client/tests/components/EditActionForm.reject-invalid.test.tsx:20  const spy = vi.spyOn(globalThis, "fetch");
      fix: a client COMPONENT test (client/**/*.test.tsx) MOCKS the data path (a stubbed/spied/assigned global `fetch`, MSW, or a `vi.mock` of the app's api/service/http module). Kit principle: NEVER mock when a real counterpart exists — a component that talks to the backend in production must talk to the REAL backend in test. The vitest harness boots a real backend (vitest.globalSetup.ts) and the fetch shim (tests/setup.ts) routes `/api` to it, so render the component and let its real `/api` calls hit the live service against the paired-branch DB; assert on what comes back. Remove the mock. (A clock — vi.useFakeTimers — or a genuinely third-party module with no real counterpart stays allowed.) (stubs the global fetch)
  [component-test-mock] client/tests/components/EditActionForm.reject-invalid.test.tsx:51  const spy = vi.spyOn(globalThis, "fetch");
      fix: a client COMPONENT test (client/**/*.test.tsx) MOCKS the data path (a stubbed/spied/assigned global `fetch`, MSW, or a `vi.mock` of the app's api/service/http module). Kit principle: NEVER mock when a real counterpart exists — a component that talks to the backend in production must talk to the REAL backend in test. The vitest harness boots a real backend (vitest.globalSetup.ts) and the fetch shim (tests/setup.ts) routes `/api` to it, so render the component and let its real `/api` calls hit the live service against the paired-branch DB; assert on what comes back. Remove the mock. (A clock — vi.useFakeTimers — or a genuinely third-party module with no real counterpart stays allowed.) (stubs the global fetch)

ASSESS a failed honest-GREEN verify for AC AC2-invalid-owner-field-message in story S3-reject-invalid-edit. The Driver made the current test pass, but the full-suite verify against the running app FAILED, some OTHER test(s) now fail.
Inspect EVERY failing test (the COMPLETE set, not a sample) and decide per test:
(a) If the current AC INTENTIONALLY supersedes behavior those failing tests encode (the latest AC wins; e.g. a prior feature's test asserts an outcome this AC deliberately changes), FLAG them so the Driver may permissively refactor ONLY those. Scan COMPREHENSIVELY: when this AC drops, removes, or renames a column / field / table / endpoint, the superseded set is NOT only the tests that NAME it in a query/INSERT/assertion – it ALSO includes FITNESS / architecture / migration tests that assert a PROPERTY of the now-gone shape (migration reversibility like "after up() then down(), <col> is reconstructed", schema-shape checks like "<col> exists", invariants over the old column). Those are superseded too – a reversibility/fitness test for an obsoleted column encodes abandoned behavior. Miss one and the verify stays red and escalates, so list ALL of them in ONE flag-superseded call:
   ./scripts/lk consort-cycle flag-superseded --feature F4-edit --story S3-reject-invalid-edit --ac AC2-invalid-owner-field-message --reason "<new AC + what changed>" --test <path_or_nodeid> [--test ...] --tdd-dir <PROJECT_ROOT>/.consort
   The flag-superseded command writes <PROJECT_ROOT>/.consort/cycles/F4-edit/S3-reject-invalid-edit/AC2-invalid-owner-field-message/superseded-tests.json. If for any reason the command will not run, FALL BACK to writing THAT EXACT file directly with the Write tool: {"tests":["<path_or_nodeid>", ...],"reason":"<why superseded>"} – do NOT search the cache / scripts / logs for the mechanism or invent a different filename. The orchestration honors that file too.
(b) If instead the failure is a GENUINE REGRESSION (the AC does NOT intend to change that behavior; the Driver's code is wrong), record your ROOT-CAUSE diagnosis so it travels to the Driver / the human instead of being lost. When the Driver can fix it, ALSO give a concrete repair directive (this routes a bounded Driver repair turn):
   ./scripts/lk consort-cycle assess-regression --feature F4-edit --story S3-reject-invalid-edit --ac AC2-invalid-owner-field-message --diagnosis "<the WHY: which behavior broke + the root cause>" [--fix "<what the Driver should change>"] --tdd-dir <PROJECT_ROOT>/.consort
   Include --fix ONLY when the fix is clear + within the Driver's reach (e.g. a wrong default, a missing filter, an off-by-one).
(c) If the code is consistent with its design but a DESIGN ARTIFACT is wrong (the failing test is unsatisfiable or flaky, or an architecture / schema / AC decision makes the behavior impossible, e.g. the architecture declares tables "inherited, no migration" that the from-base verify DB never has), it is a SPEC-DEFECT owned by that artifact's role. Record it with --spec-defect --from <role> (test-strategist for the test list, architect-reviewer for architecture decisions, dba for the schema / migration plan, spec-author for the ACs) and NO --fix; the orchestration reopens the story from that role:
   ./scripts/lk consort-cycle assess-regression --feature F4-edit --story S3-reject-invalid-edit --ac AC2-invalid-owner-field-message --spec-defect --from <role> --diagnosis "<which artifact is wrong + why>" --tdd-dir <PROJECT_ROOT>/.consort
   Leave out both --fix and --spec-defect ONLY when the fix needs a human (credentials, an external system, a product decision no design role owns); the orchestration then escalates carrying your diagnosis.
CRITICAL – recording the verdict is the ONLY output of this turn. The orchestration reads your verdict from <PROJECT_ROOT>/.consort/cycles/F4-edit/S3-reject-invalid-edit/AC2-invalid-owner-field-message/regression-assessment.json (the assess-regression command writes it). Writing green-failure.json or just explaining the fix in prose is NOT the verdict – without that file a DRIVER-FIXABLE regression wrongly escalates to a human and the sprint halts. Run the ONE command above as a SINGLE line (do not split across lines, do not wrap in bash -c). If for any reason the command will not run, FALL BACK to writing the file directly with the Write tool: {"diagnosis":"<why>","fix":"<what to change>"} at that exact path – the orchestration honors that too.
Flag ONLY tests the new AC truly supersedes; never flag a test just to make a red go away. For a regression, always record a diagnosis (+ fix when driver-fixable) – never nothing. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"sed -n 1,100p client/tests/components/EditActionForm.reject-invalid.test.tsx","description":"Read failing component test"}
- Bash {"command":"./scripts/lk consort-cycle assess-regression --feature F4-edit --story S3-reject-invalid-edit --ac AC2-invalid-owner-field-message --diagnosis \"Test-authoring defect, app correct: client/tests/components/EditActionForm.reject-invalid.test.tsx @T61 calls userEvent.selectOption (singular), which does not exist in @testing-library/user-event (the API is selectOptions), so it throws 'default.selectOption is not a function' before any assertion. Also flagged authoring smells: fetch spies in the same file (lines 20, 51) and unittest.mock patches in tests/test_reject_invalid_edit.py (lines 45, 60).\" --fix \"Edit TEST files only: (1) In EditActionForm.reject-invalid.test.tsx @T61 change userEvent.selectOption( to userEvent.selectOptions(. (2) Same file: remove vi.spyOn(globalThis,'fetch') at lines 20 and 51 and the puts() helper; prove no save happened by asserting the real stored action is unchanged (await storedAction(action)) toEqual the before-snapshot, against the real backend. (3) tests/test_reject_invalid_edit.py:45: drop patch of current_owner_name; seed a real departed/nonexistent owner id (uuid4) against the real DB and call the real service/route. Line 60: drop patch of commit with side_effect; trigger a real DB failure instead (e.g. a title containing a NUL byte \\\\x00, which Postgres rejects at UPDATE) and assert the stored row is unchanged.\" --tdd-dir <PROJECT_ROOT>/.consort","description":"Record test-authoring repair directive"}

## Final reasoning

I recorded the failure as a test defect the Driver can fix, with a repair directive limited to the test files. The app code isn't at fault.

@T61 fails because it calls `userEvent.selectOption`. user-event names that function `selectOptions`, so the test throws before reaching any assertion.

The directive also covers the flagged mocks:
- **`client/tests/components/EditActionForm.reject-invalid.test.tsx`:** fix the call above, then remove the `fetch` spies at lines 20 and 51. To show nothing was saved, compare the action stored in the real backend against a snapshot taken before the save.
- **`tests/test_reject_invalid_edit.py`:**
  - Line 45: drop the `current_owner_name` patch and use a real departed owner id against the real database.
  - Line 60: drop the patched `commit` and force a real database failure instead, using a title containing a NUL byte.
