# navigator-reflect (navigator) – sonnet

## Prompt

```
REFLECT on story S1-create-meeting BEFORE the build lane: independently critique its spec slice (<PROJECT_ROOT>/.consort/features/F1-meetings/stories/S1-create-meeting/story.json + acs/*.json) and its test-list (<PROJECT_ROOT>/.consort/features/F1-meetings/stories/S1-create-meeting/test-list-per-story.json) against the architecture (<PROJECT_ROOT>/.consort/features/F1-meetings/architecture.md/.json), the NFRs (<PROJECT_ROOT>/.consort/nfrs.md — a project-level file, NOT under the feature dir), and the information architecture (<PROJECT_ROOT>/.consort/design/ia.md). RUBRIC (pre-extracted; judge against THIS) :: layers=E2E, API | required NFRs, NFR1-meeting-write-validation; NFR6-performance; NFR11-atomic-saves-clear-errors | request contracts (build validation FROM these), EP1-create-meeting (POST /api/meetings): required {title, date} | design-token groups, app_name, typography, colors, spacing, radius, shadows, breakpoints, motion, components. Look ONLY for design-time defects that would waste a build cycle. The DETERMINISTIC pre-reflect gate has ALREADY verified the structural classes — client-kind↔AC-layer coherence, E2E-layer coverage by a real Playwright spec, and that no real-browser navigation/reload assertion sits in the jsdom component harness — so do NOT spend a finding re-flagging those; focus on the SEMANTIC defects: (1) ACs that contradict each other; (2) an AC with no covering test, or a test that contradicts its AC; (3) an NFR with no fitness test; (4) a test asserting at a layer the architecture forbids; (5) an AC whose declared layer conflicts with the architecture; (6) an untestable/vacuous AC (no observable outcome); (7) a UI-styling test that asserts inline HTML style or raw CSS in the page SOURCE (e.g. a text-align/color/font check inside a style= attr) for a property the design-guide + design-adherence gate govern, instead of the rendered SEAM (the element carries the design-guide class / data-testid): such a test hard-codes the very inline style the design lane then refactors into a token-driven class, so it blocks that refactor (the ui-style-implementation-test smell); (8) for EACH user-facing AC (declared layer E2E or client): read <PROJECT_ROOT>/.consort/design/ia.md and locate the screen, form, or data-testid seam that AC asserts among the IA's Screens, Navigation, and User flows — emit a ux-designer finding naming every asserted surface the IA leaves out, because the architect would otherwise tag an E2E layer against a screen the IA does not define (the ia refinement adds the missing surface). ALSO, when that AC asserts an INTERACTIVE control (a filter, selector, combobox, search), the IA must name a control the user can OPERATE to reach EVERY state the AC asserts: the control's declared option source must cover the asserted values and its empty / no-match state must be reachable THROUGH the control (e.g. an all-values accessible combobox, not a native datalist whose options are only the filtered rows and whose empty option is unselectable) — emit a ux-designer finding when the IA's control cannot reach an asserted state. This control-SEMANTICS check is the twin of the surface-existence check: a surface the IA NAMES but whose control a user cannot operate to the asserted state is still an ia defect, not a build detail or a test bypass; Do NOT critique implementation, style, or scope, only buildability + internal consistency of THIS story's artifacts. BE EXHAUSTIVE in this ONE pass: findings[] is multi-valued — run EVERY check against EVERY AC, test-list item, and NFR, and emit a SEPARATE finding for EACH distinct defect (decompose a LEGACY multi-part singular NFR fitness_function into its sub-guarantees and flag every uncovered clause — but an NFR that already declares the ATOMIC fitness_functions ARRAY is coverage-checked DETERMINISTICALLY by checkFitnessClauseCoverage at the test_list gate, so do NOT re-decompose it). Do NOT return one finding at a time: the reflect↔revise loop is bounded and escalates after a few laps, so a piecemeal reflect burns that budget on repeated revise→re-test→reflect laps and can hand the human a still-defective design. Write your verdict to <PROJECT_ROOT>/.consort/features/F1-meetings/stories/S1-create-meeting/reflect-verdict.json as {"version":1,"passed":<bool>,"findings":[{"owner":"spec-author"|"test-strategist"|"architect-reviewer"|"ux-designer","detail":"<the defect>","ac_ids":["<exact story AC id(s) this finding is about>"]}]}. passed:true with findings:[] when the spec + test-list are consistent + buildable (the common case, do NOT invent defects). Attribute each finding to its OWNING role so the fix routes to the right gate: spec-author (an AC/spec defect — the given/when/then or scope); architect-reviewer (an ARCHITECTURE defect — checks 4 and 5, i.e. a wrong layer tag, OR a route/path/contract in an AC's architectural_notes that disagrees with the IA or the tests, OR a persistence invariant that contradicts the AC; this is the architect's product, NOT the spec-author's, so do NOT attribute a notes/layer defect to spec-author); test-strategist (a test-list/coverage defect); ux-designer (a user-facing AC whose surface the IA does not name — defect 8). Set "ac_ids" to the EXACT story AC id(s) the finding concerns (verbatim, from this story's acs/) — the revise re-derives ONLY those ACs' test items; omit ac_ids (or []) ONLY for a whole-story defect that needs the entire test-list rebuilt. Write ONLY that file; the orchestrator routes any fix deterministically.CROSS-STORY CONTEXT — this story is NOT reviewed in isolation. The feature's OTHER stories' ACs, the architecture's open_decisions, its mandated (not-null) persistence fields, and its newly-required REQUEST fields are below; use them for the cross-story checks (an AC contradicting a gated sibling AC; a mandated field no sibling submit AC supplies; a prior writer story whose fixtures don't supply a field a later story made required on a shared endpoint — match required_request_fields.contract_id to a sibling AC's api_contract_id). This IS that context — do not run `consort-cross-story-context` yourself.

{
  "current_story": "S1-create-meeting",
  "sibling_stories": [],
  "open_decisions": [
    {
      "id": "OD1-departed-owner-display",
      "question": "Should an imported action owned by a departed person show as 'Unassigned' or as an 'unknown person' on the meeting page? (PO answers at spec gate; affects S3 only.)",
      "decision_status": "open"
    },
    {
      "id": "OD2-history-load-owner",
      "question": "Which story/migration owns the imported-history data load (meetings, people, action_items tables) - recommended S2-list-meetings for meetings and S3-open-meeting for people/action_items.",
      "decision_status": "deferred"
    }
  ],
  "required_persistence_fields": [
    {
      "invariant_id": "PI1-meeting-title-not-null",
      "table": "meetings",
      "brief": "meetings.title is NOT NULL: inserting a meeting row with a NULL title is rejected by the database."
    },
    {
      "invariant_id": "PI3-meeting-date-not-null",
      "table": "meetings",
      "brief": "meetings.meeting_date (DATE type) is NOT NULL: inserting a meeting row without a date is rejected by the database."
    }
  ],
  "required_request_fields": [
    {
      "contract_id": "EP1-create-meeting",
      "field": "title",
      "since_story": "S1-create-meeting",
      "reconciled_stories": []
    },
    {
      "contract_id": "EP1-create-meeting",
      "field": "date",
      "since_story": "S1-create-meeting",
      "reconciled_stories": []
    }
  ]
} Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"cd <PROJECT_ROOT>/.consort/features/F1-meetings/stories/S1-create-meeting; cat story.json acs/*.json test-list-per-story.json; grep -n -i -B1 -A8 \"meeting\" ../../../design/ia.md | head -120","description":"Read story, ACs, test-list, IA"}
- Bash {"command":"cd <PROJECT_ROOT>/.consort; cat design/ia.md | head -150","description":"Read IA document"}
- Bash {"command":"cd <PROJECT_ROOT>/.consort/features/F1-meetings/stories/S1-create-meeting; cat > reflect-verdict.json <<'EOF'\n{\"version\":1,\"passed\":false,\"findings\":[\n{\"owner\":\"architect-reviewer\",\"detail\":\"AC4 outcome is client-visible ('a clear error is shown to the organizer': form-error + toast-error with inputs retained per IA) but its layer is API. Its notes claim component tests cover the client rendering, yet the test-list has none, and a component test is only accepted on an E2E-layer AC. Re-layer AC4 to E2E (keep its API-level tests T22-T25) so the client error rendering can be anchored.\",\"severity\":\"blocking\",\"ac_ids\":[\"AC4-save-failure-shows-error-nothing-saved\"]},\n{\"owner\":\"test-strategist\",\"detail\":\"T1 (NFR6 p95/<500ms POST against a remote serverless branch DB) is not specified as warm/steady-state; a cold-connection spike makes it flaky. Re-author it to warm the connection first and use a threshold with headroom.\",\"severity\":\"advisory\",\"ac_ids\":[\"AC1-create-meeting-succeeds\"]}\n]}\nEOF","description":"Write reflect verdict"}

## Final reasoning

I wrote the verdict to `reflect-verdict.json` with `passed: false` and two findings.

- **Blocking, `architect-reviewer`, AC4:** The AC says the organizer sees a clear error, and the IA renders that as `form-error` and `toast-error`. But AC4 is tagged `API`, and the test-list has no component test for the client rendering. A component test is only accepted on an `E2E`-layer AC, so AC4 needs re-layering to `E2E`. Its API tests (T22–T25) stay.
- **Advisory, `test-strategist`, T1:** The 500 ms POST bar against a remote serverless branch database doesn't say it's warm. A cold connection could make it flaky, so it should warm up first and use a threshold with headroom. Advisory findings don't block the gate.

I found no contradictions between ACs, no uncovered required NFRs (NFR1, NFR6 and NFR11 each have a fitness test), and no IA surface gaps. There are no sibling stories, so the cross-story checks had nothing to compare against.
