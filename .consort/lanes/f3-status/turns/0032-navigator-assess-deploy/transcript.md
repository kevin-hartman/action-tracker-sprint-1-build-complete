# navigator-assess-deploy (navigator) – opus

## Prompt

```
ASSESS a failed full-feature DEPLOY-VERIFY for story S1-set-status-api. The story's own tests are green, but the full-feature verify against the running app FAILED on the tests below. A deterministic classifier RE-RAN each in ISOLATION (a fresh clean DB) and they ALL PASSED alone – so this is shared-state CONTAMINATION, not broken software: a test that does not OWN its DB state (typically a WHOLE-TABLE AGGREGATE – a COUNT/SUM integrity probe – asserting an ABSOLUTE total that holds on the isolated per-cycle branch but breaks once other stories' rows share the table).
Failing tests:
  tests/test_set_status_fitness.py::test_patch_emits_request_log_line

OBSERVED failure output (the deploy-verify run) — confirm the contamination shape against THIS (an assertion on an absolute whole-table total that drifted, not a crash):
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 20261227051350, create meetings
INFO  [alembic.runtime.migration] Running upgrade 20261227051350 -> 20261227052045, load meetings history
INFO  [alembic.runtime.migration] Running upgrade 20261227052045 -> 20261227052914, create people action items
INFO  [alembic.runtime.migration] Running upgrade 20261227052914 -> 20261227052915, load action items history
Verify DB: running migrations + tests against the ephemeral child branch (isolating migration fixtures).
clean-verify-db: reset the child's app schema; alembic upgrade head rebuilds it from base (CI-faithful, migration seeds included)
Feature-scoped verify (SFTDD_SCOPE_FILES): pytest[ tests/step_defs/test_set_status.py tests/test_add_action_fitness.py tests/test_create_action_fitness.py tests/test_list_meetings_fitness.py tests/test_meetings_fitness.py tests/test_open_meeting_fitness.py tests/test_set_status_fitness.py tests/test_set_status_reject_before_db.py] vitest[ none] e2e[ none]
Running Alembic migrations...
============================= test session starts ==============================
platform darwin -- Python 3.12.13, pytest-9.2.0, pluggy-1.7.0
rootdir: <PROJECT_ROOT>
configfile: pyproject.toml
plugins: bdd-9.0.1, anyio-4.16.0
collected 83 items

tests/step_defs/test_set_status.py .............                         [ 15%]
tests/test_add_action_fitness.py ....                                    [ 20%]
tests/test_create_action_fitness.py ................                     [ 39%]
tests/test_list_meetings_fitness.py .......                              [ 48%]
tests/test_meetings_fitness.py .................                         [ 68%]
tests/test_open_meeting_fitness.py ...............                       [ 86%]
tests/test_set_status_fitness.py ....F.....                              [ 98%]
tests/test_set_status_reject_before_db.py .                              [100%]

=================================== FAILURES ===================================
______________________ test_patch_emits_request_log_line _______________________

client = <starlette.testclient.TestClient object at 0x109de3e60>
db_session = <sqlalchemy.orm.session.Session object at 0x10a00f6b0>
caplog = <_pytest.logging.LogCaptureFixture object at 0x10a00c590>
capsys = <_pytest.capture.CaptureFixture object at 0x10a00dfa0>

    @pytest.mark.testid("T11")
    def test_patch_emits_request_log_line(client, db_session, caplog, capsys):
        _, aid = _seed(db_session)
        with caplog.at_level("DEBUG"):
            assert client.request("PATCH", f"/api/actions/{aid}", json={"status": "done"}).status_code == 200
        out = capsys.readouterr()
        text = caplog.text + out.out + out.err
>       assert "PATCH" in text and f"/api/actions/{aid}" in text
E       AssertionError: assert ('PATCH' in '')

tests/test_set_status_fitness.py:96: AssertionError
=============================== warnings summary ===============================
.venv/lib/python3.12/site-packages/fastapi/telemetry/_api.py:10
  <PROJECT_ROOT>/.venv/lib/python3.12/site-packages/fastapi/telemetry/_api.py:10: DeprecationWarning: The opentelemetry._logs module is deprecated since version 1.46.0 and will be removed in a future release. Use opentelemetry.logs instead.
    from opentelemetry._logs import Logger, LoggerProvider, SeverityNumber

.venv/lib/python3.12/site-packages/starlette/testclient.py:45
  <PROJECT_ROOT>/.venv/lib/python3.12/site-packages/starlette/testclient.py:45: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
    _PortalFactoryType = Callable[[], AbstractContextManager[anyio.abc.BlockingPortal]]

tests/test_create_action_fitness.py: 2 warnings
tests/test_list_meetings_fitness.py: 3 warnings
tests/test_meetings_fitness.py: 4 warnings
tests/test_open_meeting_fitness.py: 16 warnings
  <PROJECT_ROOT>/.venv/lib/python3.12/site-packages/alembic/config.py:604: DeprecationWarning: No path_separator found in configuration; falling back to legacy splitting on spaces, commas, and colons for prepend_sys_path.  Consider adding path_separator=os to Alembic config.
    util.warn_deprecated(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
FAILED tests/test_set_status_fitness.py::test_patch_emits_request_log_line - ...
============= 1 failed, 82 passed, 27 warnings in 92.08s (0:01:32) =============
```

For EACH test, prescribe HOW to make it own its state: scope BOTH the seed AND the assertion to the test's own rows (filter by the test's SKUs / a marker column), or assert a DELTA, NEVER an absolute whole-table total. Do NOT weaken the assertion's intent – keep the invariant, just scope it.
Write your scope directives to <PROJECT_ROOT>/.consort/features/F3-status/stories/S1-set-status-api/deploy-verify-scope.json as {"version":1,"story_id":"S1-set-status-api","directives":[{"node_id":"<path::test>","directive":"<how to scope it>"}]} – one entry per test you confirm is contamination-fragile. If (rarely) you judge the classifier wrong and a failure is a GENUINE regression, OMIT it from directives (write no file, or an empty directives array); the orchestration then raises it to a human instead of scoping. Write ONLY that file. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"sed -n 1,30p tests/test_set_status_fitness.py; grep -rn \"getLogger\\|fileConfig\" app migrations alembic 2>/dev/null | head","description":"Inspect test imports and logger setup"}
- Write {"file_path":"<PROJECT_ROOT>/.consort/features/F3-status/stories/S1-set-status-api/deploy-verify-scope.json","content":"{\"version\":1,\"story_id\":\"S1-set-status-api\",\"directives\":[{\"node_id\":\"tests/test_set_status_fitness.py::test_patch_emits_request_log_line\",\"directive\":\"Not a table aggregate: the contaminated state is process-global LOGGING config. Earlier in-process migration tests run alembic/env.py `fileConfig(...)` (disable_existing_loggers=True, root level WARN), which disables the already-created `app.*` loggers, so caplog captures ''. Make the test own its logging state: at test start, for the logger(s) that emit the request line (e.g. logging.getLogger('app') and every existing 'app.*' logger in logging.root.manager.loggerDict), set `.disabled = False`, `.propagate = True`, and level DEBUG (via monkeypatch.setattr so it is restored), and use `caplog.at_level('DEBUG', logger='app')`. Keep the assertion unchanged: the log text must contain 'PATCH' and f'/api/actions/{aid}' for the test's own seeded action id.\"}]}\n"}

## Final reasoning

I wrote one scope directive to `deploy-verify-scope.json` for `test_patch_emits_request_log_line`. The cause is leftover logging state from earlier tests, not shared table rows; I didn't run the fix to confirm it.

Two facts point to the cause. Alembic's `env.py` calls `fileConfig(...)`, which by default turns off loggers that already exist. All four services log through `logging.getLogger(__name__)`, so they are among the loggers that get switched off. That would leave the request line unlogged, and the test captured an empty string. I'm assuming an earlier test runs migrations in the same pytest process.

The directive tells the Driver to have the test set up its own logging. It should re-enable the `app` and `app.*` loggers, turn propagation on and set them to DEBUG, using `monkeypatch` so they're restored afterwards. It should also capture with `caplog.at_level('DEBUG', logger='app')`. The assertion stays the same: the log must contain `PATCH` and the test's own `/api/actions/{aid}`.
