# architect-reviewer (architect-reviewer) – opus

## Prompt

```
Annotate story S1-create-action-item's acceptance criteria + nfrs.md coverage. Author architectural_notes for EXACTLY these un-noted AC(s): AC5-reject-invalid-status. Story S1-create-action-item's remaining ACs (AC1-create-open-item, AC2-past-due-date-accepted, AC3-reject-bad-owner, AC4-reject-bad-due-date, AC6-failed-save-atomic) already carry valid notes and are OUT of scope this turn. Every one of this story's ACs MUST end up with a non-empty "architectural_notes" field in its acs/<AC>.json (the layer it lives in + how it realizes the design) — the design gate verifies that, and the spec-author's "layer" field does NOT count. architectural_notes are per-AC, so author the scoped ACs above even when the feature-level architecture.json already exists from an earlier story. For every E2E AC, ALSO pass consort-annotate-ac --ui-seams with the ia.md data-testid seam token(s) the AC's UI drives — the column / cell / region / empty-state / form field it asserts (e.g. "stock-cell-tracking,stock-not-tracked"). A deterministic gate checks each seam is named in <PROJECT_ROOT>/.consort/design/ia.md; if the AC needs a surface the IA does not yet name, declare the seam you need anyway and the gate routes the ux-designer to add it to ia.md. In architecture.json, make an EXPLICIT service_backed call (required): set service_backed:true if the feature persists data (a DB table/migration) or carries business logic, and then you MUST declare boundary, service, and repository layers (plus a "models" PACKAGE app/models/, one module per domain object, NOT a flat app/models.py, when it persists entities); set false ONLY for a trivial static/read-through endpoint. An Infra-layer AC or a migration/schema/storage NFR while service_backed is false hard-blocks the gate. When service_backed:true you MUST also declare architecture.json persistence_invariants[]: the DB-level guarantees the schema enforces (each with id, type one of unique|foreign_key|cascade|not_null|check|transactional|migration_reversible, table, and a one-line brief), covering unique/composite keys, foreign keys + cascade rules, NOT NULL / CHECK constraints, any transactional-atomicity boundary, and migration reversibility. The test-strategist must cover each with a real-branch test; a service_backed feature with no persistence_invariants hard-blocks the gate. When THIS story introduces a NEW read/query shape over the schema — a filter, lookup, sort, or join an AC drives (e.g. "list stock filtered by location", "look up a SKU's rows by sku") that is an INDEX candidate — declare it in architecture.json access_patterns[] (id, a one-line brief, and the table + column(s) it reads) so the DBA is pulled back in to reconsider the physical design for it; this is how a later READ story evolves the schema, since a story that adds no persistence_invariant would otherwise skip the DBA. Declare an access_pattern ONLY for a genuinely new query shape (not for every read, and not for one already covered by a prior story's pattern or a primary-key lookup). REUSE the established project architecture conventions (set by F1-meetings): boundary=app/routes (react), service=app/services, repository=app/repositories, models=app/models, infrastructure=app/database.py. Declare the SAME role -> module paths in architecture.json, do NOT remap or rename an established layer; a divergent layout hard-blocks the spec gate and mismatches the inherited code. Author this story's architectural_notes FRESH from the ACs + IA on disk this turn. On a reflect-revise re-run the self-heal clears this story's prior architectural_notes BY DESIGN, so an absent/empty prior is the expected revise state — re-derive against the corrected ACs + IA. Write every artifact under the ABSOLUTE artifact root <PROJECT_ROOT>/.consort (this feature: <PROJECT_ROOT>/.consort/features/F2-action-items/; this story: <PROJECT_ROOT>/.consort/features/F2-action-items/stories/S1-create-action-item/); use that absolute path and never resolve or guess the project root yourself.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S1-create-action-item",
  "sibling_stories": [],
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

- Bash {"command":"D=<PROJECT_ROOT>/.consort/features/F2-action-items; cat $D/stories/S1-create-action-item/acs/AC5-reject-invalid-status.json; cat $D/stories/S1-create-action-item/acs/AC3-reject-bad-owner.json; grep -o '\"id\": *\"EP[^\"]*\"' $D/architecture.json","description":"Read AC5, a sibling AC, and API contract ids"}
- Bash {"command":"./scripts/lk consort-annotate-ac --feature F2-action-items --story S1-create-action-item --ac AC5-reject-invalid-status --layer API --api-contract EP1-create-action-item --notes \"API: the status-on-create rule (OD2) lives in ActionItemService, not the route: status is optional and defaults to 'open'; any other value ('in progress', 'done', 'closed') raises ValidationError the boundary maps to 422 errors.status. Real-branch pytest-bdd test parametrizes the rejected values and asserts no action_items row was inserted.\" && ./scripts/lk consort-response-formatter --role architect-reviewer --feature F2-action-items --story S1-create-action-item","description":"Annotate AC5 and run self-check"}

## Final reasoning

I annotated AC5-reject-invalid-status as an API-layer AC and linked it to the existing `EP1-create-action-item` create endpoint; the self-check for story S1 passes. Its notes put the status rule in `ActionItemService` (status defaults to 'open', any other value returns 422 `errors.status`) and call for a real-DB test confirming nothing is saved.
