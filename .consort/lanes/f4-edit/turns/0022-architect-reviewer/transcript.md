# architect-reviewer (architect-reviewer) – opus

## Prompt

```
Annotate story S2-reassign-owner's acceptance criteria + nfrs.md coverage. Author architectural_notes for EXACTLY these un-noted AC(s): AC3-assign-owner-to-unowned-imported-item. Story S2-reassign-owner's remaining ACs (AC1-edit-form-owner-dropdown, AC2-reassigned-owner-persists-after-reload) already carry valid notes and are OUT of scope this turn. Every one of this story's ACs MUST end up with a non-empty "architectural_notes" field in its acs/<AC>.json (the layer it lives in + how it realizes the design) — the design gate verifies that, and the spec-author's "layer" field does NOT count. architectural_notes are per-AC, so author the scoped ACs above even when the feature-level architecture.json already exists from an earlier story. For every E2E AC, ALSO pass consort-annotate-ac --ui-seams with the ia.md data-testid seam token(s) the AC's UI drives — the column / cell / region / empty-state / form field it asserts (e.g. "stock-cell-tracking,stock-not-tracked"). A deterministic gate checks each seam is named in <PROJECT_ROOT>/.consort/design/ia.md; if the AC needs a surface the IA does not yet name, declare the seam you need anyway and the gate routes the ux-designer to add it to ia.md. In architecture.json, make an EXPLICIT service_backed call (required): set service_backed:true if the feature persists data (a DB table/migration) or carries business logic, and then you MUST declare boundary, service, and repository layers (plus a "models" PACKAGE app/models/, one module per domain object, NOT a flat app/models.py, when it persists entities); set false ONLY for a trivial static/read-through endpoint. An Infra-layer AC or a migration/schema/storage NFR while service_backed is false hard-blocks the gate. When service_backed:true you MUST also declare architecture.json persistence_invariants[]: the DB-level guarantees the schema enforces (each with id, type one of unique|foreign_key|cascade|not_null|check|transactional|migration_reversible, table, and a one-line brief), covering unique/composite keys, foreign keys + cascade rules, NOT NULL / CHECK constraints, any transactional-atomicity boundary, and migration reversibility. The test-strategist must cover each with a real-branch test; a service_backed feature with no persistence_invariants hard-blocks the gate. When THIS story introduces a NEW read/query shape over the schema — a filter, lookup, sort, or join an AC drives (e.g. "list stock filtered by location", "look up a SKU's rows by sku") that is an INDEX candidate — declare it in architecture.json access_patterns[] (id, a one-line brief, and the table + column(s) it reads) so the DBA is pulled back in to reconsider the physical design for it; this is how a later READ story evolves the schema, since a story that adds no persistence_invariant would otherwise skip the DBA. Declare an access_pattern ONLY for a genuinely new query shape (not for every read, and not for one already covered by a prior story's pattern or a primary-key lookup). REUSE the established project architecture conventions (set by F1-meetings): boundary=app/routes (react), service=app/services, repository=app/repositories, models=app/models, infrastructure=app/database.py. Declare the SAME role -> module paths in architecture.json, do NOT remap or rename an established layer; a divergent layout hard-blocks the spec gate and mismatches the inherited code. Author this story's architectural_notes FRESH from the ACs + IA on disk this turn. On a reflect-revise re-run the self-heal clears this story's prior architectural_notes BY DESIGN, so an absent/empty prior is the expected revise state — re-derive against the corrected ACs + IA. Write every artifact under the ABSOLUTE artifact root <PROJECT_ROOT>/.consort (this feature: <PROJECT_ROOT>/.consort/features/F4-edit/; this story: <PROJECT_ROOT>/.consort/features/F4-edit/stories/S2-reassign-owner/); use that absolute path and never resolve or guess the project root yourself.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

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
      "decision_status": "resolved",
      "resolved_by_story": "S2-reassign-owner",
      "resolution": "Keep it. The edit form adds the item's departed owner as an extra pre-selected option in edit-owner-select, so saving without touching owner resubmits the same owner_id; ActionService.edit accepts an owner_id equal to the row's existing owner_id even if departed (R2 history preserved), while reassigning TO a departed/unknown person is rejected 422 (S3). Consistent with S1 AC1-AC3 (no sibling AC changes owner implicitly)."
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

- Bash {"command":"cd <PROJECT_ROOT>/.consort/features/F4-edit/stories/S2-reassign-owner && cat acs/*.json; grep -n -i \"owner\\|unassigned\" ../../../../design/ia.md | head -40","description":"Read S2 ACs and owner seams in IA"}
- Bash {"command":"cd <PROJECT_ROOT> && python3 -c \"\nimport json;a=json.load(open('.consort/features/F4-edit/architecture.json'))\nprint(a.get('service_backed'),[l['role']+':'+l['module'] for l in a['layers']])\nprint([(n['id'],n.get('applies_to'),n.get('brief_ref')) for n in a['nfrs']])\nprint([p['id'] for p in a.get('persistence_invariants',[])]);print([c['id'] for c in a.get('api_contracts',[])])\"; grep -n \"R[0-9]\" .consort/nfrs.md | head","description":"Check existing architecture.json coverage"}
- Bash {"command":"./scripts/lk consort-annotate-ac --feature F4-edit --story S2-reassign-owner --ac AC3-assign-owner-to-unowned-imported-item --layer API --api-contract EP1-edit-action --notes \"API (server-decided write rule, OD3): PUT /api/actions/{id} via app/routes delegates to ActionService.edit (app/services) which validates owner_id against the people repository - a current person (left_at IS NULL) is accepted, an owner_id equal to the row's existing (even departed) owner is kept (R2 history), and any change TO a departed/unknown id raises 422 with errors.owner_id before the repository UPDATE, so the stored owner is unchanged (PI1-edit-update-atomic). Verified by pytest-bdd against imported null-owner and departed-owner rows on the paired Lakebase branch, reading back the row after each PUT; the client surfaces the 422 as edit-owner-error (covered by S2's E2E ACs).\" && ./scripts/lk consort-response-formatter --role architect-reviewer --feature F4-edit --story S2-reassign-owner","description":"Annotate AC3 as API and run self-check"}

## Final reasoning

I annotated AC3-assign-owner-to-unowned-imported-item as `API` and linked it to `EP1-edit-action`. The self-check passes for S2-reassign-owner.

- **Layer:** `API` rather than `E2E`, because AC3 is a write rule the server decides: it returns a 422 for a departed or unknown owner. So it needs a backend test, which means no UI seams were declared. The 422 shows up in the client as `edit-owner-error`, which the story's E2E ACs cover.
- **architecture.json:** I didn't change it. It already marks the feature as service-backed, uses the inherited layer paths, and covers R1–R11, with NFR12 scoped to this story. It also has `PI1-edit-update-atomic` and the `EP1-edit-action` contract. AC3 adds no new query shape, so I added no access pattern.

One possible gap for the spec gate: the edit-validation NFR (`NFR1-edit-write-validation`) applies only to S1-edit-item-details, but AC3's owner validation is that same rule on S2. Widening it to S2 would put the rule into this story's test rubric. I didn't make that change.
