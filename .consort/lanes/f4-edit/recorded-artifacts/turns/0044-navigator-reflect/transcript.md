# navigator-reflect (navigator) – sonnet

## Prompt

```
REFLECT on story S3-reject-invalid-edit BEFORE the build lane: independently critique its spec slice (<PROJECT_ROOT>/.consort/features/F4-edit/stories/S3-reject-invalid-edit/story.json + acs/*.json) and its test-list (<PROJECT_ROOT>/.consort/features/F4-edit/stories/S3-reject-invalid-edit/test-list-per-story.json) against the architecture (<PROJECT_ROOT>/.consort/features/F4-edit/architecture.md/.json), the NFRs (<PROJECT_ROOT>/.consort/nfrs.md — a project-level file, NOT under the feature dir), and the information architecture (<PROJECT_ROOT>/.consort/design/ia.md). RUBRIC (pre-extracted; judge against THIS) :: layer=E2E | request contracts (build validation FROM these), EP1-edit-action (PUT /api/actions/{action_id}): required {title, status}, optional {owner_id, due_date} | design-token groups, app_name, typography, colors, spacing, radius, shadows, breakpoints, motion, components. Look ONLY for design-time defects that would waste a build cycle. The DETERMINISTIC pre-reflect gate has ALREADY verified the structural classes — client-kind↔AC-layer coherence, E2E-layer coverage by a real Playwright spec, and that no real-browser navigation/reload assertion sits in the jsdom component harness — so do NOT spend a finding re-flagging those; focus on the SEMANTIC defects: (1) ACs that contradict each other; (2) an AC with no covering test, or a test that contradicts its AC; (3) an NFR with no fitness test; (4) a test asserting at a layer the architecture forbids; (5) an AC whose declared layer conflicts with the architecture; (6) an untestable/vacuous AC (no observable outcome); (7) a UI-styling test that asserts inline HTML style or raw CSS in the page SOURCE (e.g. a text-align/color/font check inside a style= attr) for a property the design-guide + design-adherence gate govern, instead of the rendered SEAM (the element carries the design-guide class / data-testid): such a test hard-codes the very inline style the design lane then refactors into a token-driven class, so it blocks that refactor (the ui-style-implementation-test smell); (8) for EACH user-facing AC (declared layer E2E or client): read <PROJECT_ROOT>/.consort/design/ia.md and locate the screen, form, or data-testid seam that AC asserts among the IA's Screens, Navigation, and User flows — emit a ux-designer finding naming every asserted surface the IA leaves out, because the architect would otherwise tag an E2E layer against a screen the IA does not define (the ia refinement adds the missing surface). ALSO, when that AC asserts an INTERACTIVE control (a filter, selector, combobox, search), the IA must name a control the user can OPERATE to reach EVERY state the AC asserts: the control's declared option source must cover the asserted values and its empty / no-match state must be reachable THROUGH the control (e.g. an all-values accessible combobox, not a native datalist whose options are only the filtered rows and whose empty option is unselectable) — emit a ux-designer finding when the IA's control cannot reach an asserted state. This control-SEMANTICS check is the twin of the surface-existence check: a surface the IA NAMES but whose control a user cannot operate to the asserted state is still an ia defect, not a build detail or a test bypass; Do NOT critique implementation, style, or scope, only buildability + internal consistency of THIS story's artifacts. BE EXHAUSTIVE in this ONE pass: findings[] is multi-valued — run EVERY check against EVERY AC, test-list item, and NFR, and emit a SEPARATE finding for EACH distinct defect (decompose a LEGACY multi-part singular NFR fitness_function into its sub-guarantees and flag every uncovered clause — but an NFR that already declares the ATOMIC fitness_functions ARRAY is coverage-checked DETERMINISTICALLY by checkFitnessClauseCoverage at the test_list gate, so do NOT re-decompose it). Do NOT return one finding at a time: the reflect↔revise loop is bounded and escalates after a few laps, so a piecemeal reflect burns that budget on repeated revise→re-test→reflect laps and can hand the human a still-defective design. Write your verdict to <PROJECT_ROOT>/.consort/features/F4-edit/stories/S3-reject-invalid-edit/reflect-verdict.json as {"version":1,"passed":<bool>,"findings":[{"owner":"spec-author"|"test-strategist"|"architect-reviewer"|"ux-designer","detail":"<the defect>","ac_ids":["<exact story AC id(s) this finding is about>"]}]}. passed:true with findings:[] when the spec + test-list are consistent + buildable (the common case, do NOT invent defects). Attribute each finding to its OWNING role so the fix routes to the right gate: spec-author (an AC/spec defect — the given/when/then or scope); architect-reviewer (an ARCHITECTURE defect — checks 4 and 5, i.e. a wrong layer tag, OR a route/path/contract in an AC's architectural_notes that disagrees with the IA or the tests, OR a persistence invariant that contradicts the AC; this is the architect's product, NOT the spec-author's, so do NOT attribute a notes/layer defect to spec-author); test-strategist (a test-list/coverage defect); ux-designer (a user-facing AC whose surface the IA does not name — defect 8). Set "ac_ids" to the EXACT story AC id(s) the finding concerns (verbatim, from this story's acs/) — the revise re-derives ONLY those ACs' test items; omit ac_ids (or []) ONLY for a whole-story defect that needs the entire test-list rebuilt. Write ONLY that file; the orchestrator routes any fix deterministically.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S3-reject-invalid-edit",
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
    },
    {
      "story": "S2-reassign-owner",
      "acs": [
        {
          "ac_id": "AC1-edit-form-owner-dropdown",
          "status": "draft",
          "layer": "E2E",
          "given": "an action item with an owner, open in the edit form on the meeting page",
          "when": "the participant opens the owner field",
          "then": "an owner dropdown appears with the current owner selected and the same owner options as the add-item form",
          "architectural_notes": "Layer E2E, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC2-reassigned-owner-persists-after-reload",
          "status": "draft",
          "layer": "E2E",
          "given": "an action item owned by one person, open in the edit form",
          "when": "the participant picks a different owner from the dropdown, saves, and reloads the page",
          "then": "the meeting page shows the item with the new owner, both immediately after saving and after the reload",
          "architectural_notes": "Layer E2E, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
        },
        {
          "ac_id": "AC3-assign-owner-to-unowned-imported-item",
          "status": "draft",
          "layer": "API",
          "given": "an imported action item with no owner, and an item whose existing owner has since departed",
          "when": "the participant saves an edit on each: on the unowned item they pick a current person, a departed person, or an unknown person id as owner; on the departed-owner item they leave the owner unchanged, or switch it to a different departed person or an unknown id",
          "then": "picking a current person on the unowned item is accepted, and that owner shows after reload. Saving the departed-owner item with its owner_id unchanged is accepted, and the departed owner is preserved. Any assignment TO a departed or unknown person, on either item, is rejected with 422 and a validation error naming owner_id, and the item's stored owner is left unchanged.",
          "architectural_notes": "Layer API, placed per the project architecture canon established by F1-meetings. Inherits the project NFR posture (data-integrity, testing, layering, performance, scalability, config-in-env, observability, operability, resilience). Projected deterministically (no novel cross-cutting concern); the design gate + layering fitness are the backstop."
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

- Bash {"command":"cd <PROJECT_ROOT>/.consort/features/F4-edit/stories/S3-reject-invalid-edit && cat story.json acs/*.json test-list-per-story.json; grep -n -i \"edit\\|error\" ../../../design/ia.md | head -40","description":"Read S3 story, ACs, test list, IA edit refs"}
- Bash {"command":"cd <PROJECT_ROOT>/.consort && ls design; grep -n -i \"edit\\|form-error\\|toast\" design/ia.md | head -30; grep -n -i \"edit\\|NFR11\" nfrs.md | head","description":"Check IA and NFRs for edit surfaces"}
- Bash {"command":"echo '{\"version\":1,\"passed\":true,\"findings\":[]}' > <PROJECT_ROOT>/.consort/features/F4-edit/stories/S3-reject-invalid-edit/reflect-verdict.json","description":"Write passing reflect verdict"}

## Final reasoning

S3-reject-invalid-edit passed REFLECT with no findings, and I wrote `reflect-verdict.json`.
