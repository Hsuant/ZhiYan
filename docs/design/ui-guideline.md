# ZhiYan UI Guideline

## Design Direction

The Web workspace uses a dark, focused learning environment inspired by the
visual language of the local PathMind reference. ZhiYan retains its own brand,
copy, information architecture, learning workflow, and implementation.

## Foundations

| Token | Value | Use |
| --- | --- | --- |
| Canvas | `#08090d` | Application background |
| Surface | `#11131a` | Panels and repeated cards |
| Raised surface | `#171923` | Active navigation and nested actions |
| Border | `#292c37` | Structural separation |
| Primary | `#7c4dff` | Primary actions and progress |
| Success | `#2dd4bf` | Completed and verified states |
| Warning | `#f2b85b` | Feasibility and assessment warnings |
| Danger | `#ff6b78` | Destructive actions |

The palette is not purely violet: neutral dark surfaces carry structure, teal
communicates successful learning progress, and amber identifies action-required
states.

## Typography

- System UI and Microsoft YaHei for Chinese readability.
- Large compressed headings only for authentication and page-level context.
- Compact 0.7-0.9rem labels inside data surfaces.
- No negative letter spacing beyond controlled display-heading branding.

## Layout

- Anonymous users see a two-column dark entry page with product proof and
  authentication.
- Authenticated users receive a fixed left-side navigation rail on wide screens.
- Narrow screens replace the rail with an off-canvas menu.
- Repeated learning plans use cards; page sections remain unframed bands.
- The active path uses a main task column plus a contextual adjustment/history
  sidebar.

## Components

- Icons use a vendored Lucide subset with its ISC notice preserved.
- Primary actions use the violet filled button.
- Secondary actions use bordered dark buttons.
- Status is communicated by a label plus color, never color alone.
- Progress uses a text value and a proportional track.
- Forms use persistent labels, validation feedback and a single primary action.
- Loading, empty, error and success states are explicit.

## Responsive Rules

- `1080px`: authentication and plan detail collapse to one primary column.
- `900px`: the application sidebar becomes an off-canvas drawer.
- `720px`: metrics and plans stack, forms become single-column, and task actions
  remain reachable without horizontal scrolling.
- Browser verification confirms `document.scrollWidth <= window.innerWidth`.

## Interaction Rules

- The desktop navigation rail expands and collapses without reloading.
- On compact screens, navigation opens as a drawer with a backdrop and Escape
  close behavior.
- Dark and light themes persist in local storage and animate icon/theme changes.
- Primary views reveal with a short translate/fade transition.
- Learning plan cards stagger into view and progress bars animate to the stored
  percentage.
- Dashboard loading uses animated skeleton surfaces while retaining a top
  progress indicator for navigation and mutations.
- Stage content, dialogs, toast feedback, and loading progress use explicit
  enter states.
- All motion is disabled or reduced under `prefers-reduced-motion`.
