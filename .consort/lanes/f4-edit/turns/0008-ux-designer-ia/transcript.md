# ux-designer-ia (ux-designer) – opus

## Prompt

```
REVISE (Product Owner): blocking smell "reflect-ia-defect": reflection gate: ia.md (Edit action surface, F4 S1 states) says save → `PATCH /api/actions/:id`, but EP1-edit-action and the ACs/tests use `PUT /api/actions/{id}` (OD2 keeps F3's PATCH {status} unchanged). The IA must say PUT so the build does not reuse the F3 status PATCH.

Re-author this story's information architecture (ia.md) screen/form/flow to address the above. Do NOT re-emit the same overlap/redundancy; if no honest, not-already-delivered behavior remains, say so as an open question rather than fabricating one.

Refine the information architecture (<PROJECT_ROOT>/.consort/design/ia.md) for story S1-edit-item-details's user-facing surfaces. Read this story's acceptance criteria (its E2E / client ACs name the screens, forms, and flows a user operates) and the established style system (<PROJECT_ROOT>/.consort/design/design-guide.json — the component vocabulary + tokens the surfaces compose from). ADD this story's surfaces to ia.md's existing sections (Screens / Navigation / User flows): each screen or form the story introduces with its route + data-testid seams, its place in the navigation, and the user flow it participates in. APPEND each new user flow at the END of the numbered list, keeping the numbers sequential. When a flow or CTA links to ANOTHER screen with a query param (e.g. a Receive CTA to `/receive?sku=<sku>`), that target screen's Screens-table row must declare the param it accepts (e.g. `/receive` (`?sku=`)). For each INTERACTIVE control a surface introduces (a filter, selector, combobox, search box, toggle), name in the Screens-table row the control's TYPE and its OPTION SOURCE and the states it must reach — e.g. a location filter is an accessible combobox whose options are ALL distinct locations (so an EMPTY or other location is selectable and its empty-state is reachable THROUGH the control), not a native datalist whose options are only the currently-filtered rows and whose popup cannot be placed. A control a user cannot operate to reach an asserted state is an IA defect to decide HERE, not a build-time accident. The refinement is ADDITIVE — extend the existing sections and compose new surfaces from the established component vocabulary; the style system (design-guide.json) is read-only context here, authored at establish. Reconcile ALL of this story's user-facing ACs on every run, including a re-run after a reflect finding: before finishing, confirm EVERY one of this story's E2E / client ACs maps to a screen or form NAMED in ia.md — an AC with no IA surface is the defect this step closes. Be terse: produce ONLY the required artifact file(s) on disk, then stop with at most a one-line confirmation. Do NOT print a plan, a summary of what you did, rationale, tables, or restate the artifacts to stdout, that output is wasted latency. The files on disk are the deliverable, not your prose.
```

## Tools used

- Bash {"command":"cd .consort/design && sed -i '' 's#save → `PATCH /api/actions/:id`, `toast-success`#save → `PUT /api/actions/:id` (full edit of title/owner/due/status; NOT F3'\"'\"'s status-only `PATCH`), `toast-success`#' ia.md && sed -i '' 's#→ `edit-action-save` → `toast-success`, `action-row` shows changes#→ `edit-action-save` (`PUT /api/actions/:id`) → `toast-success`, `action-row` shows changes#' ia.md && grep -c 'PUT /api/actions/:id' ia.md; grep -n 'PATCH' ia.md | grep -i edit","description":"Switch edit save endpoint from PATCH to PUT in IA"}

## Final reasoning

`ia.md` now says the edit save calls `PUT /api/actions/:id`, not F3's status-only `PATCH`, in both the Screens entry and flow 14; AC1–AC3 still map to the inline `edit-action-form` on `/meetings/:id`.
