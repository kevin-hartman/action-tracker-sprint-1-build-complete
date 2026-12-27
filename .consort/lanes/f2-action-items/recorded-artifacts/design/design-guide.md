# action-tracker Design Guide

Provenance: the whole look is taken from **Linear** (brief Reference 1), observed on linear.app (`browsed:linear.app`): Inter type family, indigo accent `#5E6AD2`, radius 4/6/8, shadows low/medium/high (`0 2px 4px`, `0 4px 24px`, `0 7px 32px`), green/yellow/gray status hues, dense compact rows. Linear's light app theme is used (calm, AA contrast). References 2 and 3: none. `design-guide.json` is the token source of truth.

## Design Philosophy
- Calm, dense, fast to scan: compact 36px rows, restrained color, one accent.
- Clear hierarchy: page title > section > row; tertiary text for metadata.
- Every save or failure is acknowledged. Nothing appears saved that was not.
- Desktop browser only (min 1024px); no mobile/tablet layouts.
- No delete controls anywhere.

## UI Framework and Templating
React components (client/src), routes in `App.tsx`. No hand-assembled HTML. Every interactive element carries a stable `data-testid` and accessible role/label (seams in `ia.md`). Rendering in the boundary (pages/components) layer only.

## Typography
Inter (fallback system stack); mono `ui-monospace`. Scale: text-xs 11, text-sm 12, text-base 13 (body/rows), text-md 14, text-lg 16, text-xl 20 (page title). Weights 400/500/600. Line-height body 1.5, heading 1.25, row 1.2. Dates use tabular-nums.

## Color Palette
- Brand: accent `#5E6AD2`, accent-hover `#4F5ABF`, accent-text `#FFFFFF`.
- Surface: page `#F7F8F9`, card/navbar `#FFFFFF`, row-hover `#F3F4F6`, border `#E4E5E9`, border-strong `#D0D3D9`, text primary `#1B1C1F`, secondary `#3C4049`, tertiary `#6B6F76`.
- Semantic: success `#1F7A35`/bg `#E6F4EA`; error `#C52828`/bg `#FDECEC`; info = accent.
- Status: open `#5C6370` on `#F0F1F3`; in progress `#8A6100` on `#FDF3D7`; done `#1F7A35` on `#E6F4EA` (all AA).
- Priority (Sprint 2): low `#5C6370`, medium `#3B5BA9`, high `#B54708`.

## Spacing
space-1 4, space-2 8, space-3 12, space-4 16, space-5 24, space-6 32, space-7 48; sizes badge 20, select 24, control 28, input 32, row 36, content-max 960. Radius sm 4, md 6, lg 8, pill 999. Shadows sm / md / lg + focus ring (2px accent). Motion transition-base 0.12s. Breakpoint desktop 1024px.

## Components
| Component | Class | Rules |
|---|---|---|
| Navbar | `navbar` | plain-text title `navbar__title`, links `navbar__link` |
| App title | `app-title` | plain text "action-tracker"; no logo/icon |
| Page | `page` | `page__header`, `page__title`, max 960px |
| Card | `card` | forms live in cards |
| Button | `btn` | `btn--primary`, `btn--secondary`, `btn--ghost`; no delete variant |
| Form field | `field` | persistent `field__label`; `field__error` names the field, role=alert |
| Owner select | `owner-select` | dropdown of people on record, never free text |
| Meeting list | `meeting-list` | dense rows `meeting-list__row`: title + date |
| Action table | `action-table` | title / owner / due / status columns |
| Muted value | `muted-value` | "Unassigned", "No due date" – never blank |
| Status badge | `badge` | `badge--open` ○, `badge--in-progress` ◐, `badge--done` ● – text label always |
| Status select | `status-select` | change status any direction, inline in row |
| Priority | `priority` | `priority--low/medium/high`, text label (Sprint 2) |
| Filter bar | `filter-bar` | Overdue checkbox + Filter by owner (Sprint 2) |
| Empty state | `empty-state` | heading + copy + CTA |
| Toast | `toast` | `toast--success` auto-dismiss, `toast--error` persists |
| Error banner | `error-banner` | failed save / database unreachable, role=alert |

## Iconography
No icon set, no logo and no app icon asset (brief: title is plain text). Favicon: browser default (none shipped). Status glyphs are Unicode shapes (○ ◐ ●) paired with text, decorative (`aria-hidden`).

## User Feedback Principles
- Every save shows a success toast; every failure an error toast or `error-banner`.
- Validation errors appear next to the field, naming it ("Owner is required").
- Failed save or unreachable database: clear error, form keeps input, nothing shown as saved.
- Explicit empty states: "No meetings yet", "No actions in this meeting".
- Keyboard-only operable; visible focus ring (`--shadow-focus`) on every control. Status/priority never by color alone. WCAG AA contrast.

## Adherence contract
E2E (Playwright): `assertDesignAdherence` (:root vs this JSON), `checkHardcodedValues`, `checkRequiredSeams`, `checkFeedbackPresent`, `checkRouteReachability`, `checkTokenConsumption`.
