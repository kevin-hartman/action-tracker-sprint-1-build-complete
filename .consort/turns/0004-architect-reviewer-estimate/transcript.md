# architect-reviewer-estimate (architect-reviewer) – opus

## Prompt

```
Estimate each proposed candidate feature with a t-shirt size (XS/S/M/L/XL) and write planning/estimates.json, so the Product Owner can commit a backlog that fits sprint capacity. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"cat .consort/planning/feature-proposals.md; ls .consort/planning/","description":"Read candidate feature proposals"}
- Write {"file_path":"<PROJECT_ROOT>/.consort/planning/estimates.json","content":"{\n  \"estimates\": [\n    { \"feature_id\": \"F1-meetings\", \"size\": \"L\", \"rationale\": \"Foundation: meetings table + migration, create/list/detail endpoints, three UI views, and reading imported history with null owner/due-date and departed-owner states.\" },\n    { \"feature_id\": \"F2-action-items\", \"size\": \"M\", \"rationale\": \"Action-item create endpoint with server-side owner/due-date/status validation, people dropdown read, inline-error E2E, atomic save; builds on F1 frame.\" },\n    { \"feature_id\": \"F3-status\", \"size\": \"S\", \"rationale\": \"Single status-update endpoint constrained to three values plus a keyboard-accessible text-label control; must leave imported null fields untouched.\" },\n    { \"feature_id\": \"F4-edit\", \"size\": \"M\", \"rationale\": \"Edit/reassign endpoint and form reusing F2 dropdown, with partial-validation rule for imported rows lacking owner or due date.\" }\n  ]\n}\n","description":"Write t-shirt size estimates for candidates"}

## Final reasoning

I wrote the sizes to `.consort/planning/estimates.json`: F1-meetings L, F2-action-items M, F3-status S, F4-edit M.
