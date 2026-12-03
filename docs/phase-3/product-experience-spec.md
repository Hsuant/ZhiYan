# Phase 3 Product Experience Specification

## Information Architecture

The authenticated workspace contains:

- Dashboard: current plan, next executable step, progress, and plan cards.
- Learning plans: status filtering, path access, pause, resume, archive, and
  delete.
- Plan detail: stages, tasks, dependencies, assessments, recommendations, and
  immutable version summaries, plus schedule adjustment with optimistic version
  checking.
- Task detail: objective, description, criteria, prerequisites, knowledge keys,
  notes, resources, and AI assistance.
- Assessments: history and knowledge mastery based only on assessment results.
- Analytics: measured study minutes, completion distribution, schedule risk, and
  traceable feedback.
- Knowledge structure: reusable topic nodes and prerequisite explanations.
- Account settings: profile, export, and account deletion.

## Interaction States

Implemented states include loading skeletons, empty states, inline errors,
toast success/failure messages, network failure copy, confirmation dialogs for
destructive actions, disabled AI buttons during requests, and stable
idempotency keys for plan creation retries.

## Responsive and Accessibility Behavior

- Desktop uses a fixed navigation rail; widths below 900 px use a drawer and
  top bar.
- Form fields have visible labels.
- Dialogs use native `dialog` semantics.
- Focusable controls are native buttons, links, inputs, and selects.
- Reduced-motion preferences disable nonessential animation.
- The latest browser check used a 788 x 774 viewport. All tested routes had
  document width below viewport width and no console errors.

## Known Limits

- A 390 px emulated viewport was not available in the local browser-control
  surface. The 720 px CSS breakpoint is implemented but not device-emulated in
  this report.
- WCAG 2.2 AA has not received a formal audit; no conformance claim is made.

