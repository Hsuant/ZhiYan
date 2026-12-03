# ZhiYan Design System

## Tokens

The Web client uses shared custom properties for:

- Background, surface, muted surface, and raised surface colors.
- Violet primary actions and focus rings.
- Teal completion/progress, amber caution, and red destructive states.
- Spacing, borders, shadows, and radius.
- Typography and readable line heights.

Cards and panels use radii of 8 px or less. Dense operational views avoid
decorative containers within containers.

## Components

Implemented component classes include buttons, inputs, selects, cards, badges,
dialogs, progress bars, toasts, empty states, loading skeletons, bar charts,
record rows, task rows, resource rows, and confirmation dialogs.

## Interaction Rules

- Destructive actions require a native dialog confirmation.
- Primary actions use text or icon plus text only when the command is not
  universally recognizable.
- Loading an operation disables ambiguous repeated submission visually and uses
  server-side idempotency where data creation is involved.
- Success and failure messages are announced through the existing live region.
- Empty and error copy explains the next recovery action.

