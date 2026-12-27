# architect-reviewer (architect-reviewer) – opus

## Prompt

```
Annotate story S2-set-status-ui's acceptance criteria + nfrs.md coverage. Author architectural_notes for ALL of story S2-set-status-ui's ACs: AC1-change-status-on-meeting-page, AC2-keyboard-only, AC3-text-status-labels, AC4-save-failure-feedback. Every one of this story's ACs MUST end up with a non-empty "architectural_notes" field in its acs/<AC>.json (the layer it lives in + how it realizes the design) — the design gate verifies that, and the spec-author's "layer" field does NOT count. architectural_notes are per-AC, so author the scoped ACs above even when the feature-level architecture.json already exists from an earlier story. For every E2E AC, ALSO pass consort-annotate-ac --ui-seams with the ia.md data-testid seam token(s) the AC's UI drives — the column / cell / region / empty-state / form field it asserts (e.g. "stock-cell-tracking,stock-not-tracked"). A deterministic gate checks each seam is named in <PROJECT_ROOT>/.consort/design/ia.md; if the AC needs a surface the IA does not yet name, declare the seam you need anyway and the gate routes the ux-designer to add it to ia.md. In architecture.json, make an EXPLICIT service_backed call (required): set service_backed:true if the feature persists data (a DB table/migration) or carries business logic, and then you MUST declare boundary, service, and repository layers (plus a "models" PACKAGE app/models/, one module per domain object, NOT a flat app/models.py, when it persists entities); set false ONLY for a trivial static/read-through endpoint. An Infra-layer AC or a migration/schema/storage NFR while service_backed is false hard-blocks the gate. When service_backed:true you MUST also declare architecture.json persistence_invariants[]: the DB-level guarantees the schema enforces (each with id, type one of unique|foreign_key|cascade|not_null|check|transactional|migration_reversible, table, and a one-line brief), covering unique/composite keys, foreign keys + cascade rules, NOT NULL / CHECK constraints, any transactional-atomicity boundary, and migration reversibility. The test-strategist must cover each with a real-branch test; a service_backed feature with no persistence_invariants hard-blocks the gate. When THIS story introduces a NEW read/query shape over the schema — a filter, lookup, sort, or join an AC drives (e.g. "list stock filtered by location", "look up a SKU's rows by sku") that is an INDEX candidate — declare it in architecture.json access_patterns[] (id, a one-line brief, and the table + column(s) it reads) so the DBA is pulled back in to reconsider the physical design for it; this is how a later READ story evolves the schema, since a story that adds no persistence_invariant would otherwise skip the DBA. Declare an access_pattern ONLY for a genuinely new query shape (not for every read, and not for one already covered by a prior story's pattern or a primary-key lookup). REUSE the established project architecture conventions (set by F1-meetings): boundary=app/routes (react), service=app/services, repository=app/repositories, models=app/models, infrastructure=app/database.py. Declare the SAME role -> module paths in architecture.json, do NOT remap or rename an established layer; a divergent layout hard-blocks the spec gate and mismatches the inherited code. Author this story's architectural_notes FRESH from the ACs + IA on disk this turn. On a reflect-revise re-run the self-heal clears this story's prior architectural_notes BY DESIGN, so an absent/empty prior is the expected revise state — re-derive against the corrected ACs + IA. Write every artifact under the ABSOLUTE artifact root <PROJECT_ROOT>/.consort (this feature: <PROJECT_ROOT>/.consort/features/F3-status/; this story: <PROJECT_ROOT>/.consort/features/F3-status/stories/S2-set-status-ui/); use that absolute path and never resolve or guess the project root yourself.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S2-set-status-ui",
  "sibling_stories": [
    {
      "story": "S1-set-status-api",
      "acs": [
        {
          "ac_id": "AC1-any-direction-transition",
          "status": "draft",
          "layer": "API",
          "given": "an existing action item whose saved status is done",
          "when": "a status update to open is submitted via the API (and likewise any other of open, in progress, done)",
          "then": "the request succeeds and reading the item back returns the newly set status",
          "architectural_notes": "API: PATCH /api/actions/{id} in app/routes/actions.py delegates to ActionService.set_status (app/services/action_service.py), which accepts any of open/in progress/done from any current status with no transition guard, and ActionRepository.update_status (app/repositories/action_repository.py) persists it in one transaction (PI1). Read-back via the PATCH 200 body and inherited GET /api/meetings/{id}, tested on the real branch."
        },
        {
          "ac_id": "AC2-rejects-invalid-status",
          "status": "draft",
          "layer": "API",
          "given": "an existing action item with saved status open",
          "when": "a status update with a value other than open, in progress or done is submitted via the API",
          "then": "the request is rejected with a clear validation message naming the allowed values, and the item's saved status remains open",
          "architectural_notes": "API: validation is owned once by ActionService using the shared allowed-status set; any other value raises a ValidationError the boundary maps to 422 errors.status naming open, in progress, done, before any repository write. The inherited ck_action_items_status CHECK is the DB backstop and the transaction rolls back, so the saved status stays open (NFR1, PI1)."
        },
        {
          "ac_id": "AC3-preserves-owner-and-due",
          "status": "draft",
          "layer": "API",
          "given": "an imported action item with no owner and no due date",
          "when": "its status is changed via the API",
          "then": "the status change succeeds and the item still has no owner and no due date (other fields unchanged)",
          "architectural_notes": "API: the route reads only the status field and ActionRepository.update_status issues an UPDATE of the status column alone, so owner_id/due_date (NULL on imported rows, unconstrained per R3) are never written or validated. Verified on an imported unowned/undated history row on the real branch (NFR2, PI1)."
        }
      ]
    }
  ],
  "open_decisions": [
    {
      "id": "OD1-status-endpoint-shape",
      "question": "Is the status change a dedicated PATCH /api/actions/{id} {status} or part of F4's general edit endpoint?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-set-status-api",
      "resolution": "PATCH /api/actions/{id} reading only status (IA flow 12). F4 may extend the same resource with more fields; status validation stays single-sourced in ActionService."
    },
    {
      "id": "OD2-status-read-back",
      "question": "How does AC1 'read the item back'?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-set-status-api",
      "resolution": "Via the inherited GET /api/meetings/{id} (F1 EP3) actions[] plus the PATCH 200 body; no new GET-single-action endpoint is added."
    }
  ],
  "required_persistence_fields": [],
  "required_request_fields": [
    {
      "contract_id": "EP1-set-action-status",
      "field": "status",
      "since_story": "S1-set-status-api",
      "reconciled_stories": []
    }
  ]
} Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"R=<PROJECT_ROOT>/.consort; cd $R/features/F3-status; cat architecture.json; for f in stories/S2-set-status-ui/acs/*.json; do echo \"== $f\"; cat $f; done; grep -n -i \"status\" $R/design/ia.md | head -60","description":"Read architecture, S2 ACs, IA status seams"}
- Bash {"command":"cd <PROJECT_ROOT>\nL=\"./scripts/lk consort-annotate-ac --feature F3-status --story S2-set-status-ui\"\n$L --ac AC1-change-status-on-meeting-page --layer E2E --api-contract EP1-set-action-status --ui-seams \"action-row,status-select,action-status,toast-success\" --notes \"E2E client<->server round-trip: the per-row native status-select in client/src/components (via a hooks/api setStatus call) PATCHes EP1 /api/actions/{id}, handled by app/routes/actions.py -> ActionService.set_status -> ActionRepository.update_status (PI1). Persistence is verified by a Playwright reload of /meetings/:id re-reading inherited GET /api/meetings/{id}; the test seeds its own action via the add-action form so it owns its state.\"\n$L --ac AC2-keyboard-only --layer E2E --api-contract EP1-set-action-status --ui-seams \"status-select,action-status,toast-success\" --notes \"E2E: keyboard operability is realized by using a native <select> (accessible name 'Status for <title>') in the meeting-page action table, so Tab focus + Arrow/typeahead selection fires change and the same EP1 PATCH path. Playwright drives it with keyboard only and asserts the saved value after reload; accessibility is a client presentation concern with no server changes.\"\n$L --ac AC3-text-status-labels --layer E2E --ui-seams \"action-status\" --notes \"E2E presentation of server data: the action-status .badge renders the status string from inherited GET /api/meetings/{id} actions[] as visible text (open / in progress / done), color secondary. Owned by the client action-table row component; component tests cover all three labels and the e2e seeds items and sets statuses via the UI before asserting text.\"\n$L --ac AC4-save-failure-feedback --layer E2E --api-contract EP1-set-action-status --ui-seams \"status-select,action-status,toast-error\" --e2e-exempt \"a server save failure cannot be induced against the shared live deployment without mocking the PATCH endpoint (forbidden)\" --notes \"E2E-layer UI outcome realized client-side: on a non-2xx EP1 response the status hook keeps the last saved value, reverts status-select + action-status, and shows toast-error (role=alert). Covered by component tests rendering an error response plus S1's real-branch API test that a failed commit returns {error} and leaves the row unchanged (PI1, NFR11).\"\n./scripts/lk consort-response-formatter --role architect-reviewer --feature F3-status --story S2-set-status-ui; grep -n \"^#\" .consort/features/F3-status/architecture.md","description":"Annotate S2 ACs and run self-check"}
- Bash {"command":"cd <PROJECT_ROOT>\na(){ ./scripts/lk consort-annotate-ac --feature F3-status --story S2-set-status-ui \"$@\"; }\na --ac AC1-change-status-on-meeting-page --layer E2E --api-contract EP1-set-action-status --ui-seams \"action-row,status-select,action-status,toast-success\" --notes \"E2E client<->server round-trip: the per-row native status-select in client/src/components (via a hooks/api setStatus call) PATCHes EP1 /api/actions/{id}, handled by app/routes/actions.py -> ActionService.set_status -> ActionRepository.update_status (PI1). Persistence is verified by a Playwright reload of /meetings/:id re-reading inherited GET /api/meetings/{id}; the test seeds its own action via the add-action form so it owns its state.\"\na --ac AC2-keyboard-only --layer E2E --api-contract EP1-set-action-status --ui-seams \"status-select,action-status,toast-success\" --notes \"E2E: keyboard operability is realized by using a native <select> (accessible name 'Status for <title>') in the meeting-page action table, so Tab focus + Arrow/typeahead selection fires change and the same EP1 PATCH path. Playwright drives it with keyboard only and asserts the saved value after reload; accessibility is a client presentation concern with no server changes.\"\na --ac AC3-text-status-labels --layer E2E --ui-seams \"action-status\" --notes \"E2E presentation of server data: the action-status .badge renders the status string from inherited GET /api/meetings/{id} actions[] as visible text (open / in progress / done), color secondary. Owned by the client action-table row component; component tests cover all three labels and the e2e seeds items and sets statuses via the UI before asserting text.\"\na --ac AC4-save-failure-feedback --layer E2E --api-contract EP1-set-action-status --ui-seams \"status-select,action-status,toast-error\" --e2e-exempt \"a server save failure cannot be induced against the shared live deployment without mocking the PATCH endpoint (forbidden)\" --notes \"E2E-layer UI outcome realized client-side: on a non-2xx EP1 response the status hook keeps the last saved value, reverts status-select + action-status, and shows toast-error (role=alert). Covered by component tests rendering an error response plus S1's real-branch API test that a failed commit returns {error} and leaves the row unchanged (PI1, NFR11).\"\n./scripts/lk consort-response-formatter --role architect-reviewer --feature F3-status --story S2-set-status-ui","description":"Annotate S2 ACs and run self-check"}
- Read {"file_path":"<PROJECT_ROOT>/.consort/features/F3-status/architecture.md","offset":20}
- Edit {"replace_all":false,"file_path":"<PROJECT_ROOT>/.consort/features/F3-status/architecture.md","old_string":"fitness tests for NFR1, NFR2, NFR6, NFR11.\n","new_string":"fitness tests for NFR1, NFR2, NFR6, NFR11.\n\nS2-set-status-ui (all E2E, React SPA, no server change): AC1–AC3 verified by Playwright against the live app + paired branch, each test seeding its own action through the UI (native `status-select`, keyboard path for AC2, `action-status` text badge for AC3). AC4 (save failure) is e2e-exempt — a real save failure cannot be induced on the shared deployment without mocking the PATCH (forbidden); it is covered by client component tests (revert + `toast-error`) plus S1's real-branch failed-commit API test (NFR11). No new access pattern or persistence invariant.\n"}

## Final reasoning

I annotated all four S2-set-status-ui ACs as `E2E`, and the self-check passes. AC4-save-failure-feedback is marked e2e-exempt. A real save failure can't be triggered on the shared deployment without mocking the PATCH endpoint, which is forbidden. Client component tests and S1's real-database failed-save API test cover it instead. I added a short S2 note to `architecture.md`. `architecture.json` is unchanged because S2 adds no new query shape and no new database guarantee.
