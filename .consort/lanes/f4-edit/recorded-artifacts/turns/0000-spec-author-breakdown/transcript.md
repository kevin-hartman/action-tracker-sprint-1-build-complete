# spec-author-breakdown (spec-author) – sonnet

## Prompt

```
Break feature F4-edit down into its stories. WRITE the breakdown to <PROJECT_ROOT>/.consort: first <PROJECT_ROOT>/.consort/features/F4-edit/feature-spec.json (id, name, status "draft", tdd_mode, and a NON-EMPTY stories[] array of the story ids), then a stub dir per story under <PROJECT_ROOT>/.consort/features/F4-edit/stories/<S>/ (story.md + story.json, id + one-line scope; NO acceptance criteria here). ON EVERY STORY AFTER THE FIRST, its story.json MUST include "independence": { "distinct_from_prior": true, "rationale": "<the distinct behavior this story adds beyond the prior stories>" } – apply the story-independence test (could you build the earlier story fully and have this one still genuinely unbuilt?); if not, fold or re-scope it. A later story that omits independence hard-blocks its spec gate, so set it now. Then run the breakdown self-check (./scripts/lk consort-response-formatter --role spec-author --feature F4-edit, NO --story) and fix anything it flags before returning. feature-spec.json is REQUIRED – a prose list of stories in your reply is NOT the breakdown, and do NOT claim it "already exists". UI track is ON: decompose into stories that include the E2E (UI) story for each user-facing capability (a screen the user interacts with), not API-only stories. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"cd <PROJECT_ROOT>/.consort; cat features/F4-edit/feature-request.md; ls features/F4-edit; cat registration.json 2>/dev/null | head -50","description":"Read feature request and registration"}
- Bash {"command":"cd features/F4-edit && python3 - <<'E'\nimport json,os\nS=[(\"S1-edit-item-details\",\"Edit an item's details from the meeting page and see them persist after reload\",None),\n(\"S2-reassign-owner\",\"Reassign an item to a different owner via the shared owner dropdown\",\"Reassigning changes the owner, which S1's detail edit does not touch.\"),\n(\"S3-reject-invalid-edit\",\"Reject an invalid owner/due date with a field message, and show a clear error with nothing half-saved on a failed save\",\"Adds validation rejection and failed-save atomicity, absent from the successful edit and reassign paths.\")]\njson.dump({\"id\":\"F4-edit\",\"name\":\"Edit an action item and reassign its owner\",\"status\":\"draft\",\"tdd_mode\":\"N=1\",\"stories\":[s[0] for s in S]},open(\"feature-spec.json\",\"w\"),indent=2)\nfor i,t,r in S:\n    d=f\"stories/{i}\";os.makedirs(d,exist_ok=True)\n    j={\"id\":i,\"asA\":\"meeting participant\",\"iWantTo\":t[0].lower()+t[1:],\"soThat\":\"the tracker reflects changed plans\",\"requires_e2e\":True}\n    if r:j[\"independence\"]={\"distinct_from_prior\":True,\"rationale\":r}\n    json.dump(j,open(d+\"/story.json\",\"w\"),indent=2)\n    open(d+\"/story.md\",\"w\").write(f\"# {i}\\n\\n{t}\\n\")\nE\ncd ../..; ./scripts/lk consort-response-formatter --role spec-author --feature F4-edit 2>&1 | tail -5","description":"Write breakdown and run self-check"}
- Bash {"command":"cd <PROJECT_ROOT> && ./scripts/lk consort-response-formatter --role spec-author --feature F4-edit 2>&1 | tail -5","description":"Run breakdown self-check"}

## Final reasoning

I wrote the F4-edit breakdown to disk: `feature-spec.json` plus stubs for S1-edit-item-details, S2-reassign-owner and S3-reject-invalid-edit. The self-check reports that the spec-author output conforms.

I set `requires_e2e: true` on all three stories. S2 and S3 carry `independence`.
