# action-tracker — Design brief

action-tracker shows who owns what after each meeting. It is a desktop-browser
app for a single local user: a list of meetings, and a meeting page listing its
action items with owner, due date and status. The experience should be calm,
dense and fast to scan, and every save or failure is clearly acknowledged.

## References

- **Reference 1 — Linear (https://linear.app).** **Take the whole look:** layout,
  dense lists, colors, typography, spacing and status indicators. Compact
  list rows that scan quickly, restrained color, clear hierarchy. Unlike a
  color-only dot, status is always shown with its text label.
- **Reference 2** — none.
- **Reference 3** — none.

## Brand constraints

- No brand colors, logo or custom fonts; the UX Designer derives the palette,
  typography and spacing from Linear.
- The app title "action-tracker" is plain text — no logo, no app icon asset.

## Interaction constraints

- Desktop browser only; no mobile or tablet layout.
- Owner is chosen from a dropdown of people on record, never free text. An
  action with no owner shows as **Unassigned**; one with no due date shows an
  explicit "No due date", never a blank cell.
- Status can be changed in any direction at any time, directly from the list.
- Forms never fail silently: a validation problem is shown next to the field,
  naming it; a failed save or an unreachable database shows a clear error message
  and nothing appears saved that was not.
- Empty states are explicit (no meetings yet, no actions in this meeting).
- No delete controls anywhere.

## Accessibility constraints

- Everything works with the keyboard alone, with a visible focus indicator.
- Text and status labels meet WCAG AA contrast.
- Status (and later priority) is conveyed by its text label, never by color
  alone.
- Form inputs have persistent visible labels, not placeholder-only.
