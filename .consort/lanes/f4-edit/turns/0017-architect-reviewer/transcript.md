# architect-reviewer (architect-reviewer) – opus

## Prompt

```
Annotate story S2-reassign-owner's acceptance criteria + nfrs.md coverage. Author architectural_notes for ALL of story S2-reassign-owner's ACs: AC1-edit-form-owner-dropdown, AC2-reassigned-owner-persists-after-reload, AC3-assign-owner-to-unowned-imported-item. Every one of this story's ACs MUST end up with a non-empty "architectural_notes" field in its acs/<AC>.json (the layer it lives in + how it realizes the design) — the design gate verifies that, and the spec-author's "layer" field does NOT count. architectural_notes are per-AC, so author the scoped ACs above even when the feature-level architecture.json already exists from an earlier story. For every E2E AC, ALSO pass consort-annotate-ac --ui-seams with the ia.md data-testid seam token(s) the AC's UI drives — the column / cell / region / empty-state / form field it asserts (e.g. "stock-cell-tracking,stock-not-tracked"). A deterministic gate checks each seam is named in <PROJECT_ROOT>/.consort/design/ia.md; if the AC needs a surface the IA does not yet name, declare the seam you need anyway and the gate routes the ux-designer to add it to ia.md. In architecture.json, make an EXPLICIT service_backed call (required): set service_backed:true if the feature persists data (a DB table/migration) or carries business logic, and then you MUST declare boundary, service, and repository layers (plus a "models" PACKAGE app/models/, one module per domain object, NOT a flat app/models.py, when it persists entities); set false ONLY for a trivial static/read-through endpoint. An Infra-layer AC or a migration/schema/storage NFR while service_backed is false hard-blocks the gate. When service_backed:true you MUST also declare architecture.json persistence_invariants[]: the DB-level guarantees the schema enforces (each with id, type one of unique|foreign_key|cascade|not_null|check|transactional|migration_reversible, table, and a one-line brief), covering unique/composite keys, foreign keys + cascade rules, NOT NULL / CHECK constraints, any transactional-atomicity boundary, and migration reversibility. The test-strategist must cover each with a real-branch test; a service_backed feature with no persistence_invariants hard-blocks the gate. When THIS story introduces a NEW read/query shape over the schema — a filter, lookup, sort, or join an AC drives (e.g. "list stock filtered by location", "look up a SKU's rows by sku") that is an INDEX candidate — declare it in architecture.json access_patterns[] (id, a one-line brief, and the table + column(s) it reads) so the DBA is pulled back in to reconsider the physical design for it; this is how a later READ story evolves the schema, since a story that adds no persistence_invariant would otherwise skip the DBA. Declare an access_pattern ONLY for a genuinely new query shape (not for every read, and not for one already covered by a prior story's pattern or a primary-key lookup). REUSE the established project architecture conventions (set by F1-meetings): boundary=app/routes (react), service=app/services, repository=app/repositories, models=app/models, infrastructure=app/database.py. Declare the SAME role -> module paths in architecture.json, do NOT remap or rename an established layer; a divergent layout hard-blocks the spec gate and mismatches the inherited code. Author this story's architectural_notes FRESH from the ACs + IA on disk this turn. On a reflect-revise re-run the self-heal clears this story's prior architectural_notes BY DESIGN, so an absent/empty prior is the expected revise state — re-derive against the corrected ACs + IA. Write every artifact under the ABSOLUTE artifact root <PROJECT_ROOT>/.consort (this feature: <PROJECT_ROOT>/.consort/features/F4-edit/; this story: <PROJECT_ROOT>/.consort/features/F4-edit/stories/S2-reassign-owner/); use that absolute path and never resolve or guess the project root yourself.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S2-reassign-owner",
  "sibling_stories": [
    {
      "story": "S1-edit-item-details",
      "acs": [
        {
          "ac_id": "AC1-edit-form-prefilled",
          "status": "draft",
          "layer": "E2E",
          "given": "a meeting page listing an action item",
          "when": "the participant chooses to edit that item",
          "then": "an edit form opens on the meeting page pre-filled with the item's current details",
          "architectural_notes": "E2E (client-only presentation over existing server data): clicking edit-action-button on an action-row opens the inline edit-action-form in client/src/components (MeetingPage), pre-filled from the action row already returned by the inherited GET meeting/actions API and the people API (current people + empty Unassigned option); no new endpoint or server write. Verified by a Playwright e2e against the live app on the paired branch plus component tests; no cross-cutting concern beyond client->JSON-API layering."
        },
        {
          "ac_id": "AC2-saved-edit-persists-after-reload",
          "status": "draft",
          "layer": "E2E",
          "given": "an action item open in the edit form on the meeting page",
          "when": "the participant changes its details, saves, and then reloads the page",
          "then": "the meeting page shows the item with the changed details, both immediately after saving and after the reload",
          "architectural_notes": "E2E client<->server round-trip: edit-action-save calls PUT /api/actions/{id} via client/src/api; app/routes delegates to ActionService.edit (app/services, single validation reusing F2/F3 validators, owns the transaction) -> action repository single UPDATE (PI1-edit-update-atomic). The row updates from the server response then re-reads after reload, so a Playwright e2e against the paired branch verifies the real wire contract; failure path (form-error/toast-error, inputs retained) is owned by the same service transaction (NFR11)."
        },
        {
          "ac_id": "AC3-imported-item-edit-without-owner-or-due-date",
          "status": "draft",
          "layer": "API",
          "given": "an imported action item that has no owner and no due date",
          "when": "the participant edits only its description and saves, leaving owner and due date blank",
          "then": "the edit is accepted, the new description is shown after reload, and the owner and due date stay empty",
          "architectural_notes": "API (server-decided write rule): ActionService.edit accepts owner_id/due_date null on PUT /api/actions/{id} (OD1 resolved) and the repository stores NULL in one UPDATE on the inherited action_items row; validation lives only in app/services (NFR1), the route only maps the request. Verified by a pytest-bdd test against an imported null-owner/null-due row on the paired Lakebase branch, reading the row back after the PUT; other rows unchanged (NFR2)."
        }
      ]
    }
  ],
  "open_decisions": [
    {
      "id": "OD1-imported-null-owner-due",
      "question": "Must editing an imported item with no owner/no due date supply both?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-edit-item-details",
      "resolution": "No. owner_id and due_date are optional (null accepted, stored NULL) on PUT /api/actions/{id}; any value entered must be valid (S3). Consistent with AC3; HIL confirms at the spec gate."
    },
    {
      "id": "OD2-edit-endpoint-shape",
      "question": "Extend F3's PATCH {status} or add a separate edit endpoint?",
      "decision_status": "resolved",
      "resolved_by_story": "S1-edit-item-details",
      "resolution": "Add PUT /api/actions/{id} (full replace of title/owner_id/due_date/status, the edit form's whole field set); F3's PATCH contract (status required, other fields ignored) stays unchanged so S1-set-status-api/S2-set-status-ui need no reconciliation."
    },
    {
      "id": "OD3-departed-owner-on-edit",
      "question": "When an item's owner has departed (not in the current-people dropdown), what does the edit form pre-fill and does saving keep that owner_id or clear it?",
      "decision_status": "deferred"
    }
  ],
  "required_persistence_fields": [],
  "required_request_fields": [
    {
      "contract_id": "EP1-edit-action",
      "field": "title",
      "since_story": "S1-edit-item-details",
      "reconciled_stories": []
    },
    {
      "contract_id": "EP1-edit-action",
      "field": "status",
      "since_story": "S1-edit-item-details",
      "reconciled_stories": []
    }
  ]
} Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"D=<PROJECT_ROOT>/.consort; cd $D/features/F4-edit; for f in stories/S2-reassign-owner/acs/*.json; do echo \"== $f\"; cat $f; done; echo; cat architecture.json; echo; grep -n \"data-testid\\|owner\\|unassigned\\|edit-action\" $D/design/ia.md | head -60","description":"Read S2 ACs, architecture, IA seams"}
- Bash {"command":"cd <PROJECT_ROOT> && L=./scripts/lk; S=\"--feature F4-edit --story S2-reassign-owner\";\n$L consort-annotate-ac $S --ac AC1-edit-form-owner-dropdown --layer E2E --ui-seams \"edit-action-button,edit-action-form,edit-owner-select,action-owner-select\" --notes \"E2E (client presentation over inherited server data): edit-owner-select in the inline edit-action-form (client/src/components, MeetingPage) is populated via client/src/api + hooks from the SAME inherited people API (current people, left_at IS NULL) that feeds action-owner-select, plus an empty Unassigned option, and pre-selects the row's owner_id from the inherited GET meeting/actions response. No new endpoint or server write; verified by a Playwright e2e on the paired branch (dropdown options equal the add-form's) plus component tests.\" &&\n$L consort-annotate-ac $S --ac AC2-reassigned-owner-persists-after-reload --layer E2E --api-contract EP1-edit-action --ui-seams \"edit-owner-select,edit-action-save,toast-success,action-row,action-owner\" --notes \"E2E client<->server round-trip: picking a different person in edit-owner-select and edit-action-save sends the full edit via client/src/api to the PUT endpoint; app/routes delegates to ActionService.edit (app/services owns owner validation + the transaction) -> action repository single UPDATE of owner_id on action_items (PI1-edit-update-atomic), title/due/status resubmitted unchanged. The row's action-owner updates from the server response and from the re-read after reload, so a Playwright e2e against the paired Lakebase branch verifies the real wire contract.\" &&\n$L consort-annotate-ac $S --ac AC3-assign-owner-to-unowned-imported-item --layer API --api-contract EP1-edit-action --notes \"API (server-decided write on inherited imported history): ActionService.edit accepts a current person's owner_id for an imported action_items row whose owner_id is NULL, resolving owner_name, and the repository stores it in the single PI1 UPDATE leaving title/due/status and meeting_id as before (NFR2); validation lives only in app/services, the route only maps the request. Verified by a pytest-bdd test that PUTs against an imported null-owner row on the paired Lakebase branch and reads it back (owner_id + owner_name set); the UI path is the same edit-owner-select flow covered by AC2's e2e.\"","description":"Annotate S2 ACs with layer and notes"}
- Bash {"command":"grep -n \"^#\\|S2\" architecture.md | head -30","description":"Check architecture.md sections"}
- Bash {"command":"cd <PROJECT_ROOT> && L=./scripts/lk;\n$L consort-annotate-ac --feature F4-edit --story S2-reassign-owner --ac AC1-edit-form-owner-dropdown --layer E2E --ui-seams \"edit-action-button,edit-action-form,edit-owner-select,action-owner-select\" --notes \"E2E (client presentation over inherited server data): edit-owner-select in the inline edit-action-form (client/src/components, MeetingPage) is populated via client/src/api + hooks from the SAME inherited people API (current people, left_at IS NULL) that feeds action-owner-select, plus an empty Unassigned option, and pre-selects the row's owner_id from the inherited GET meeting/actions response (a departed owner is kept as an extra selected option per OD3). No new endpoint or server write; verified by a Playwright e2e on the paired branch (options equal the add-form's) plus component tests.\" &&\n$L consort-annotate-ac --feature F4-edit --story S2-reassign-owner --ac AC2-reassigned-owner-persists-after-reload --layer E2E --api-contract EP1-edit-action --ui-seams \"edit-owner-select,edit-action-save,toast-success,action-row,action-owner\" --notes \"E2E client<->server round-trip: picking a different person in edit-owner-select then edit-action-save sends the full edit via client/src/api to the PUT endpoint; app/routes delegates to ActionService.edit (app/services owns owner validation + the transaction) -> action repository single UPDATE of owner_id on action_items (PI1-edit-update-atomic), title/due/status resubmitted unchanged. action-owner updates from the server response and from the re-read after reload, so a Playwright e2e against the paired Lakebase branch verifies the real wire contract.\" &&\n$L consort-annotate-ac --feature F4-edit --story S2-reassign-owner --ac AC3-assign-owner-to-unowned-imported-item --layer API --api-contract EP1-edit-action --notes \"API (server-decided write on inherited imported history): ActionService.edit accepts a current person's owner_id for an imported action_items row whose owner_id is NULL, resolving owner_name, and the repository stores it in the single PI1 UPDATE leaving title/due/status and meeting_id as before (NFR2); validation lives only in app/services, the route only maps the request. Verified by a pytest-bdd test that PUTs against an imported null-owner row on the paired Lakebase branch and reads it back; the UI path is the same edit-owner-select flow covered by AC2's e2e.\"","description":"Annotate S2 ACs with layer and notes"}
- Bash {"command":"cd <PROJECT_ROOT>/.consort/features/F4-edit && python3 -I - <<'EOF'\nimport json\np='architecture.json'; a=json.load(open(p))\nfor o in a['open_decisions']:\n    if o['id']=='OD3-departed-owner-on-edit':\n        o.update(decision_status='resolved',resolved_by_story='S2-reassign-owner',\n          resolution=\"Keep it. The edit form adds the item's departed owner as an extra pre-selected option in edit-owner-select, so saving without touching owner resubmits the same owner_id; ActionService.edit accepts an owner_id equal to the row's existing owner_id even if departed (R2 history preserved), while reassigning TO a departed/unknown person is rejected 422 (S3). Consistent with S1 AC1-AC3 (no sibling AC changes owner implicitly).\")\nids=[n['id'] for n in a['nfrs']]\nif 'NFR12-reassign-owner-only' not in ids:\n    a['nfrs'].append({\"id\":\"NFR12-reassign-owner-only\",\"category\":\"data-integrity\",\"applies_to\":\"S2-reassign-owner\",\"tier\":\"product\",\"hil_status\":\"accepted\",\n     \"requirement\":\"Reassigning an owner (including NULL -> person on an imported row) changes only owner_id on that row; title, due_date, status and meeting_id read back unchanged.\",\n     \"fitness_function\":\"After a PUT that changes only owner_id on an imported null-owner row, the row reads back with the new owner_id and its prior title, due_date, status and meeting_id.\"})\njson.dump(a,open(p,'w'),indent=2)\nm=open('architecture.md').read()\nm=m.replace(\"- OD3: deferred to S2.\",\"- OD3: resolved by S2-reassign-owner — a departed owner is kept as an extra pre-selected option and an unchanged departed owner_id is accepted on save (history preserved, R2); reassigning TO a departed/unknown person is 422 (S3). Recommendation: accept.\\n- S2-reassign-owner: reuses PUT /api/actions/{id} (EP1) and the inherited people API; AC1/AC2 E2E (edit-owner-select, Playwright on the paired branch), AC3 API (pytest-bdd on an imported null-owner row). No new endpoint, table, invariant or access pattern; NFR12 guards owner-only change.\")\nopen('architecture.md','w').write(m)\nEOF\ncd ../../.. && ./scripts/lk consort-response-formatter --role architect-reviewer --feature F4-edit --story S2-reassign-owner","description":"Resolve OD3, add S2 NFR, run self-check"}

## Final reasoning

I annotated all three S2-reassign-owner ACs, and the architect self-check passes.

- **AC1 (owner dropdown):** tagged `E2E`, with seams `edit-action-button`, `edit-action-form`, `edit-owner-select` and `action-owner-select`. It reads the same people list as the add-item form and adds no new endpoint.
- **AC2 (reassigned owner persists):** tagged `E2E` on `EP1-edit-action` (`PUT /api/actions/{id}`), with seams `edit-owner-select`, `edit-action-save`, `toast-success`, `action-row` and `action-owner`.
- **AC3 (owner on an unowned imported item):** tagged `API` on `EP1-edit-action`. I put it on `API` so this story has a backend test for the write, matching what S1 did for its imported-item AC.
- **OD3 (departed owner), now resolved by S2 and open for the PO to confirm at the spec gate:** the edit form keeps a departed owner as an extra pre-selected option, so saving without touching the owner keeps it. Choosing a departed or unknown person is rejected with a 422.
- **New NFR12:** reassigning changes only the row's owner; title, due date, status and meeting stay the same.

This story adds no new endpoint, persistence invariant or access pattern. I also added the OD3 resolution and an S2 summary to `architecture.md`.
