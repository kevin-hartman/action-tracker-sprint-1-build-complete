# architect-reviewer (architect-reviewer) – opus

## Prompt

```
REVISE (reflection gate): blocking smell "reflect-architecture-defect": reflection gate: AC1 architectural_notes say 'Playwright seeds its own person via the branch and asserts it is offered and a departed one is not'. That conflicts with T63/T64 ('no out-of-band seeding') and with the e2e rule that seeds go only through the app's /api. No people-create endpoint exists, and EP2 is read-only per OD5. Rewrite the notes so the e2e compares the select to the app's own GET /api/people, and so departed-person exclusion is asserted in the component or API layer.

This is a reflect ARCHITECTURE defect on the architect's own product: the flagged AC's architectural_notes (its layer, the route/path/contract, or a persistence invariant) were cleared and must be RE-ANNOTATED to resolve it — re-derive them against the ACs, the IA (ia.md), and architecture.json so the layer tag, the route/path, and the invariants agree with the IA and the tests. The acceptance criteria themselves are intact; author the architectural annotations only. The named fix is REQUIRED: the re-annotation MUST resolve the exact inconsistency described – do NOT omit it, weaken it, or defer it to an open question. If it genuinely cannot be resolved as written, name the concrete blocker; do not punt.

Annotate story S2-add-item-from-meeting-page's acceptance criteria + nfrs.md coverage. Author architectural_notes for ALL of story S2-add-item-from-meeting-page's ACs: AC1-owner-dropdown-lists-people, AC2-submit-shows-open-item-in-list, AC3-missing-owner-error-next-to-field, AC4-bad-due-date-error-next-to-field, AC5-failed-save-clear-error. Every one of this story's ACs MUST end up with a non-empty "architectural_notes" field in its acs/<AC>.json (the layer it lives in + how it realizes the design) — the design gate verifies that, and the spec-author's "layer" field does NOT count. architectural_notes are per-AC, so author the scoped ACs above even when the feature-level architecture.json already exists from an earlier story. For every E2E AC, ALSO pass consort-annotate-ac --ui-seams with the ia.md data-testid seam token(s) the AC's UI drives — the column / cell / region / empty-state / form field it asserts (e.g. "stock-cell-tracking,stock-not-tracked"). A deterministic gate checks each seam is named in <PROJECT_ROOT>/.consort/design/ia.md; if the AC needs a surface the IA does not yet name, declare the seam you need anyway and the gate routes the ux-designer to add it to ia.md. In architecture.json, make an EXPLICIT service_backed call (required): set service_backed:true if the feature persists data (a DB table/migration) or carries business logic, and then you MUST declare boundary, service, and repository layers (plus a "models" PACKAGE app/models/, one module per domain object, NOT a flat app/models.py, when it persists entities); set false ONLY for a trivial static/read-through endpoint. An Infra-layer AC or a migration/schema/storage NFR while service_backed is false hard-blocks the gate. When service_backed:true you MUST also declare architecture.json persistence_invariants[]: the DB-level guarantees the schema enforces (each with id, type one of unique|foreign_key|cascade|not_null|check|transactional|migration_reversible, table, and a one-line brief), covering unique/composite keys, foreign keys + cascade rules, NOT NULL / CHECK constraints, any transactional-atomicity boundary, and migration reversibility. The test-strategist must cover each with a real-branch test; a service_backed feature with no persistence_invariants hard-blocks the gate. When THIS story introduces a NEW read/query shape over the schema — a filter, lookup, sort, or join an AC drives (e.g. "list stock filtered by location", "look up a SKU's rows by sku") that is an INDEX candidate — declare it in architecture.json access_patterns[] (id, a one-line brief, and the table + column(s) it reads) so the DBA is pulled back in to reconsider the physical design for it; this is how a later READ story evolves the schema, since a story that adds no persistence_invariant would otherwise skip the DBA. Declare an access_pattern ONLY for a genuinely new query shape (not for every read, and not for one already covered by a prior story's pattern or a primary-key lookup). REUSE the established project architecture conventions (set by F1-meetings): boundary=app/routes (react), service=app/services, repository=app/repositories, models=app/models, infrastructure=app/database.py. Declare the SAME role -> module paths in architecture.json, do NOT remap or rename an established layer; a divergent layout hard-blocks the spec gate and mismatches the inherited code. Author this story's architectural_notes FRESH from the ACs + IA on disk this turn. On a reflect-revise re-run the self-heal clears this story's prior architectural_notes BY DESIGN, so an absent/empty prior is the expected revise state — re-derive against the corrected ACs + IA. Write every artifact under the ABSOLUTE artifact root <PROJECT_ROOT>/.consort (this feature: <PROJECT_ROOT>/.consort/features/F2-action-items/; this story: <PROJECT_ROOT>/.consort/features/F2-action-items/stories/S2-add-item-from-meeting-page/); use that absolute path and never resolve or guess the project root yourself.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S2-add-item-from-meeting-page",
  "sibling_stories": [
    {
      "story": "S1-create-action-item",
      "acs": [
        {
          "ac_id": "AC1-create-open-item",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a person is on record",
          "when": "a create request is sent for that meeting with a non-blank title, that person as owner, a valid due date, and no status",
          "then": "the item is created and returned with that title, that single owner (id and name), that due date and status 'open', and exactly one stored item exists for the request, owned by that person",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC2-past-due-date-accepted",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a person is on record",
          "when": "a create request is sent with a valid title and owner and a due date earlier than today",
          "then": "the item is accepted and stored with that past due date unchanged",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC3-reject-bad-owner",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists",
          "when": "a create request is sent with the owner missing, or with an owner who is not a current person on record, and otherwise valid fields",
          "then": "the request is rejected with an error naming the owner field, and no action item is saved",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC4-reject-bad-due-date",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a person is on record",
          "when": "a create request is sent with the due date missing, not in YYYY-MM-DD form, or an impossible calendar date (e.g. 2026-02-30), and otherwise valid fields",
          "then": "the request is rejected with an error naming the due_date field, and no action item is saved",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC5-reject-invalid-status",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a person is on record",
          "when": "a create request is sent with a status value that is not a valid action status, and otherwise valid fields",
          "then": "the request is rejected with an error naming the status field, and no action item is saved",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC6-failed-save-atomic",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a create request passes validation",
          "when": "the save fails after validation (the owner is removed before the save completes, the commit fails, or the database is unreachable)",
          "then": "a clear error is returned and no action item exists for the request, in particular none without an owner",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC7-reject-missing-title",
          "status": "draft",
          "layer": "API",
          "given": "a meeting exists and a person is on record",
          "when": "a create request is sent with the title missing, empty, or whitespace-only, and a valid owner and due date",
          "then": "the request is rejected with an error naming the title field, and no action item is saved",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        }
      ]
    }
  ],
  "open_decisions": [
    {
      "id": "OD1-on-record-owner",
      "question": "Does a person with left_at set count as 'on record' for a NEW action's owner?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-create-action-item",
      "resolution": "No: a valid owner is a people row with left_at IS NULL. Departed owners render 'Unassigned' (F1 OD1), so assigning one would create an effectively unowned item. S2's owner dropdown lists the same current people."
    },
    {
      "id": "OD2-status-on-create",
      "question": "Which status values are accepted on create?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-create-action-item",
      "resolution": "status is optional and defaults to 'open'; 'open' is accepted; any other value (including invalid strings) returns 422 errors.status. Consistent with 'starts open' and AC5; S2 never sends status."
    },
    {
      "id": "OD3-due-date-granularity",
      "question": "Is due_date date-only or date+time?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-create-action-item",
      "resolution": "Date-only ISO 'YYYY-MM-DD' (matches the existing DATE column and the IA's type=date input)."
    },
    {
      "id": "OD4-db-level-owner-rule",
      "question": "Should the one-owner rule for NEW items also be enforced in the DB (e.g. a NOT VALID CHECK owner_id IS NOT NULL), given R3 keeps owner_id unconstrained until F7 and legacy unowned rows must remain editable (F4)?",
      "decision_status": "deferred"
    },
    {
      "id": "OD5-scope-people-list-endpoint",
      "question": "S2 AC1's owner dropdown needs the current people list, but no people read endpoint exists (F1 only exposes meetings). Add GET /api/people?",
      "decision_status": "resolved",
      "resolved_by_story": "S2-add-item-from-meeting-page",
      "resolution": "Yes: add read-only GET /api/people (EP2) via app/routes/people.py -> app/services/people_service.py -> app/repositories/people_repository.py returning current people (left_at IS NULL, ordered by name); same rule as OD1, so the dropdown and S1's owner validation agree. Read-only, no migration; surfaced to the PO at Gate 2."
    }
  ],
  "required_persistence_fields": [],
  "required_request_fields": [
    {
      "contract_id": "EP1-create-action-item",
      "field": "title",
      "since_story": "S1-create-action-item",
      "reconciled_stories": []
    },
    {
      "contract_id": "EP1-create-action-item",
      "field": "owner_id",
      "since_story": "S1-create-action-item",
      "reconciled_stories": []
    },
    {
      "contract_id": "EP1-create-action-item",
      "field": "due_date",
      "since_story": "S1-create-action-item",
      "reconciled_stories": []
    }
  ]
} Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"cd <PROJECT_ROOT>/.consort; for f in features/F2-action-items/stories/S2-add-item-from-meeting-page/acs/*.json; do echo \"== $f\"; cat \"$f\"; done; python3 -c \"import json;a=json.load(open('features/F2-action-items/architecture.json'));print(json.dumps(a.get('api_contracts'),indent=1))\"; grep -n \"data-testid\\|owner\\|due\\|error\\|action\" design/ia.md | head -80","description":"Read S2 ACs, API contracts, and IA seams"}
- Bash {"command":"cd <PROJECT_ROOT> && A=\"./scripts/lk consort-annotate-ac --feature F2-action-items --story S2-add-item-from-meeting-page\" && \n$A --ac AC1-owner-dropdown-lists-people --layer E2E --api-contract EP2-list-current-people --ui-seams \"add-action-form,action-owner-select,action-due-input,action-title-input\" --notes \"E2E client<->server contract: MeetingDetailPage's add-action-form populates action-owner-select from the app's own GET /api/people (EP2, read-only per OD5: app/routes/people.py -> app/services/people_service.py -> app/repositories/people_repository.py, left_at IS NULL ordered by name). The Playwright e2e seeds NOTHING out-of-band: it creates its meeting only via the app's POST /api/meetings, fetches GET /api/people through the same deployed app, and asserts the select's non-placeholder option names equal that response exactly (plus a native <select> with no free-text entry and a type=date action-due-input). Departed-person exclusion is NOT asserted in the e2e (no people-create endpoint exists and EP2 is read-only): it is defended by an API-layer pytest-bdd test of EP2 against the paired branch (a left_at-set person is absent from the list) and a component test rendering the select from a supplied people list.\" &&\n$A --ac AC2-submit-shows-open-item-in-list --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-title-input,action-owner-select,action-due-input,add-action-submit,toast-success,action-table,action-row,action-title,action-owner,action-due,action-status\" --notes \"E2E round-trip: the client POSTs {title, owner_id, due_date} (never status, per OD2) to EP1 via client/src/api, then refreshes the meeting's action list and renders the new action-row (title, owner name, due, status open), surviving reload. Validation/default-open/transaction live in app/services/action_service.py behind app/routes; persistence via app/repositories only. The e2e creates its meeting through the app's POST /api/meetings and picks an owner from the options GET /api/people actually returns (no out-of-band seeding); it is skipped/fails clearly if no current person exists rather than inserting one.\" &&\n$A --ac AC3-missing-owner-error-next-to-field --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-owner-select,action-owner-error,add-action-submit,action-table\" --notes \"E2E client<->server contract: submitting with the empty 'Choose owner' placeholder sends no owner_id; the service rejects with 422 errors.owner_id (S1 AC3 rule, validated at the boundary/service, nothing persisted) and the client maps errors.owner_id onto action-owner-error adjacent to action-owner-select (aria-describedby). The e2e uses a meeting created via the app's POST /api/meetings and asserts no action-row appears, before and after reload, using only the app's own API for state.\" &&\n$A --ac AC4-bad-due-date-error-next-to-field --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-due-input,action-due-error,add-action-submit,action-table\" --notes \"E2E client<->server contract: a cleared/invalid action-due-input is submitted to EP1; the service rejects with 422 errors.due_date (date-only YYYY-MM-DD per OD3, S1 AC4 rule) and the client maps it onto action-due-error adjacent to the input. Owner is chosen from the options GET /api/people returns and the meeting is created via POST /api/meetings (no out-of-band seeding); the e2e asserts no action-row before and after reload.\" &&\n$A --ac AC5-failed-save-clear-error --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,form-error,toast-error,action-table,add-action-submit\" --e2e-exempt \"no satisfiable full-journey e2e: a server save failure (DB unreachable/commit failure) cannot be induced against the single shared deployed app without endpoint mocking, which is forbidden\" --notes \"UI presentation of a non-field server failure: the client maps a 409/500/503 {error} from EP1 to form-error (role=alert) + toast-error, adds no row, and retains inputs; covered by component tests feeding the error envelope. The no-half-save guarantee is the service-layer transaction in app/services/action_service.py, defended by S1 AC6's API-layer real-branch test (rollback leaves no action, owned or unowned).\" && ./scripts/lk consort-response-formatter --role architect-reviewer --feature F2-action-items --story S2-add-item-from-meeting-page","description":"Re-annotate S2 ACs and run self-check"}
- Bash {"command":"cd <PROJECT_ROOT> && A(){ ./scripts/lk consort-annotate-ac --feature F2-action-items --story S2-add-item-from-meeting-page \"$@\"; } && \nA --ac AC1-owner-dropdown-lists-people --layer E2E --api-contract EP2-list-current-people --ui-seams \"add-action-form,action-owner-select,action-due-input,action-title-input\" --notes \"E2E client<->server contract: MeetingDetailPage's add-action-form populates action-owner-select from the app's own GET /api/people (EP2, read-only per OD5: app/routes/people.py -> app/services/people_service.py -> app/repositories/people_repository.py, left_at IS NULL ordered by name). The Playwright e2e seeds NOTHING out-of-band: it creates its meeting only via the app's POST /api/meetings, fetches GET /api/people through the same deployed app, and asserts the select's non-placeholder option names equal that response exactly (plus a native <select> with no free-text entry and a type=date action-due-input). Departed-person exclusion is NOT asserted in the e2e (no people-create endpoint exists and EP2 is read-only): it is defended by an API-layer pytest-bdd test of EP2 against the paired branch (a left_at-set person is absent from the list) and a component test rendering the select from a supplied people list.\" &&\nA --ac AC2-submit-shows-open-item-in-list --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-title-input,action-owner-select,action-due-input,add-action-submit,toast-success,action-table,action-row,action-title,action-owner,action-due,action-status\" --notes \"E2E round-trip: the client POSTs {title, owner_id, due_date} (never status, per OD2) to EP1 via client/src/api, then refreshes the meeting's action list and renders the new action-row (title, owner name, due, status open), surviving reload. Validation/default-open/transaction live in app/services/action_service.py behind app/routes; persistence via app/repositories only. The e2e creates its meeting through the app's POST /api/meetings and picks an owner from the options GET /api/people actually returns (no out-of-band seeding); it fails clearly if no current person exists rather than inserting one.\" &&\nA --ac AC3-missing-owner-error-next-to-field --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-owner-select,action-owner-error,add-action-submit,action-table\" --notes \"E2E client<->server contract: submitting with the empty 'Choose owner' placeholder sends no owner_id; the service rejects with 422 errors.owner_id (S1 AC3 rule, nothing persisted) and the client maps errors.owner_id onto action-owner-error adjacent to action-owner-select (aria-describedby). The e2e uses a meeting created via the app's POST /api/meetings and asserts no action-row appears before and after reload, using only the app's own API for state.\" &&\nA --ac AC4-bad-due-date-error-next-to-field --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,action-due-input,action-due-error,add-action-submit,action-table\" --notes \"E2E client<->server contract: a cleared/invalid action-due-input is submitted to EP1; the service rejects with 422 errors.due_date (date-only YYYY-MM-DD per OD3, S1 AC4 rule) and the client maps it onto action-due-error adjacent to the input. Owner is chosen from the options GET /api/people returns and the meeting is created via POST /api/meetings (no out-of-band seeding); the e2e asserts no action-row before and after reload.\" &&\nA --ac AC5-failed-save-clear-error --layer E2E --api-contract EP1-create-action-item --ui-seams \"add-action-form,form-error,toast-error,action-table,add-action-submit\" --e2e-exempt \"no satisfiable full-journey e2e: a server save failure (DB unreachable/commit failure) cannot be induced against the single shared deployed app without endpoint mocking, which is forbidden\" --notes \"UI presentation of a non-field server failure: the client maps a 409/500/503 {error} from EP1 to form-error (role=alert) + toast-error, adds no row, and retains inputs; covered by component tests feeding the error envelope. The no-half-save guarantee is the service-layer transaction in app/services/action_service.py, defended by S1 AC6's API-layer real-branch test (rollback leaves no action, owned or unowned).\" && ./scripts/lk consort-response-formatter --role architect-reviewer --feature F2-action-items --story S2-add-item-from-meeting-page","description":"Re-annotate S2 ACs and run self-check"}

## Final reasoning

I re-annotated all five S2 acceptance criteria and the self-check passes. AC1's notes now have the e2e create its meeting through the app's `POST /api/meetings` and check the owner dropdown against the app's own `GET /api/people`, with no out-of-band seeding. Checking that departed people are left out of the dropdown moves to an API-level test of `GET /api/people` against the real branch database, plus a component test of the dropdown.
