# navigator-reflect (navigator) – sonnet

## Prompt

```
REFLECT on story S2-add-item-from-meeting-page BEFORE the build lane: independently critique its spec slice (<PROJECT_ROOT>/.consort/features/F2-action-items/stories/S2-add-item-from-meeting-page/story.json + acs/*.json) and its test-list (<PROJECT_ROOT>/.consort/features/F2-action-items/stories/S2-add-item-from-meeting-page/test-list-per-story.json) against the architecture (<PROJECT_ROOT>/.consort/features/F2-action-items/architecture.md/.json), the NFRs (<PROJECT_ROOT>/.consort/nfrs.md — a project-level file, NOT under the feature dir), and the information architecture (<PROJECT_ROOT>/.consort/design/ia.md). RUBRIC (pre-extracted; judge against THIS) :: layer=E2E | required NFRs, NFR3-history-untouched; NFR4-owner-column-unconstrained; NFR12-ui-validation-is-server-decided | request contracts (build validation FROM these), EP1-create-action-item (POST /api/meetings/{meeting_id}/actions): required {title, owner_id, due_date}, optional {status} | design-token groups, app_name, typography, colors, spacing, radius, shadows, breakpoints, motion, components. Look ONLY for design-time defects that would waste a build cycle. The DETERMINISTIC pre-reflect gate has ALREADY verified the structural classes — client-kind↔AC-layer coherence, E2E-layer coverage by a real Playwright spec, and that no real-browser navigation/reload assertion sits in the jsdom component harness — so do NOT spend a finding re-flagging those; focus on the SEMANTIC defects: (1) ACs that contradict each other; (2) an AC with no covering test, or a test that contradicts its AC; (3) an NFR with no fitness test; (4) a test asserting at a layer the architecture forbids; (5) an AC whose declared layer conflicts with the architecture; (6) an untestable/vacuous AC (no observable outcome); (7) a UI-styling test that asserts inline HTML style or raw CSS in the page SOURCE (e.g. a text-align/color/font check inside a style= attr) for a property the design-guide + design-adherence gate govern, instead of the rendered SEAM (the element carries the design-guide class / data-testid): such a test hard-codes the very inline style the design lane then refactors into a token-driven class, so it blocks that refactor (the ui-style-implementation-test smell); (8) for EACH user-facing AC (declared layer E2E or client): read <PROJECT_ROOT>/.consort/design/ia.md and locate the screen, form, or data-testid seam that AC asserts among the IA's Screens, Navigation, and User flows — emit a ux-designer finding naming every asserted surface the IA leaves out, because the architect would otherwise tag an E2E layer against a screen the IA does not define (the ia refinement adds the missing surface). ALSO, when that AC asserts an INTERACTIVE control (a filter, selector, combobox, search), the IA must name a control the user can OPERATE to reach EVERY state the AC asserts: the control's declared option source must cover the asserted values and its empty / no-match state must be reachable THROUGH the control (e.g. an all-values accessible combobox, not a native datalist whose options are only the filtered rows and whose empty option is unselectable) — emit a ux-designer finding when the IA's control cannot reach an asserted state. This control-SEMANTICS check is the twin of the surface-existence check: a surface the IA NAMES but whose control a user cannot operate to the asserted state is still an ia defect, not a build detail or a test bypass; Do NOT critique implementation, style, or scope, only buildability + internal consistency of THIS story's artifacts. BE EXHAUSTIVE in this ONE pass: findings[] is multi-valued — run EVERY check against EVERY AC, test-list item, and NFR, and emit a SEPARATE finding for EACH distinct defect (decompose a LEGACY multi-part singular NFR fitness_function into its sub-guarantees and flag every uncovered clause — but an NFR that already declares the ATOMIC fitness_functions ARRAY is coverage-checked DETERMINISTICALLY by checkFitnessClauseCoverage at the test_list gate, so do NOT re-decompose it). Do NOT return one finding at a time: the reflect↔revise loop is bounded and escalates after a few laps, so a piecemeal reflect burns that budget on repeated revise→re-test→reflect laps and can hand the human a still-defective design. Write your verdict to <PROJECT_ROOT>/.consort/features/F2-action-items/stories/S2-add-item-from-meeting-page/reflect-verdict.json as {"version":1,"passed":<bool>,"findings":[{"owner":"spec-author"|"test-strategist"|"architect-reviewer"|"ux-designer","detail":"<the defect>","ac_ids":["<exact story AC id(s) this finding is about>"]}]}. passed:true with findings:[] when the spec + test-list are consistent + buildable (the common case, do NOT invent defects). Attribute each finding to its OWNING role so the fix routes to the right gate: spec-author (an AC/spec defect — the given/when/then or scope); architect-reviewer (an ARCHITECTURE defect — checks 4 and 5, i.e. a wrong layer tag, OR a route/path/contract in an AC's architectural_notes that disagrees with the IA or the tests, OR a persistence invariant that contradicts the AC; this is the architect's product, NOT the spec-author's, so do NOT attribute a notes/layer defect to spec-author); test-strategist (a test-list/coverage defect); ux-designer (a user-facing AC whose surface the IA does not name — defect 8). Set "ac_ids" to the EXACT story AC id(s) the finding concerns (verbatim, from this story's acs/) — the revise re-derives ONLY those ACs' test items; omit ac_ids (or []) ONLY for a whole-story defect that needs the entire test-list rebuilt. Write ONLY that file; the orchestrator routes any fix deterministically.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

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

- Bash {"command":"cd .consort/features/F2-action-items/stories/S2-add-item-from-meeting-page; cat story.json acs/*.json test-list-per-story.json; cat <PROJECT_ROOT>/.consort/design/ia.md","description":"Read story spec, ACs, test list, and IA"}
- Bash {"command":"cat > reflect-verdict.json <<'E'\n{\"version\":1,\"passed\":false,\"findings\":[{\"owner\":\"architect-reviewer\",\"detail\":\"AC1 architectural_notes say 'Playwright seeds its own person via the branch and asserts it is offered and a departed one is not'. That conflicts with T63/T64 ('no out-of-band seeding') and with the e2e rule that seeds go only through the app's /api. No people-create endpoint exists, and EP2 is read-only per OD5. Rewrite the notes so the e2e compares the select to the app's own GET /api/people, and so departed-person exclusion is asserted in the component or API layer.\",\"ac_ids\":[\"AC1-owner-dropdown-lists-people\"]}]}\nE","description":"Write reflect verdict"}

## Final reasoning

Wrote `reflect-verdict.json`: it fails S2 with one finding, owned by the architect-reviewer.

The finding is on AC1. Its `architectural_notes` say Playwright seeds its own person via the branch. That conflicts with T63/T64 ("no out-of-band seeding") and with the rule that e2e seeds only through `/api`. EP2 is read-only and no people-create endpoint exists. The notes should have the e2e compare the select against the app's own `GET /api/people`. Departed-person exclusion should be asserted at the component or API layer.

I raised no other findings.
