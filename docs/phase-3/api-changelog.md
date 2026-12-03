# Phase 3 API Changelog

## Learning Plans

- Added `POST /api/v1/learning-plans/{id}/pause`.
- Added `POST /api/v1/learning-plans/{id}/resume`.
- Added `POST /api/v1/learning-plans/{id}/archive`.
- Added `POST /api/v1/learning-plans/{id}/adjustments/schedule` with optimistic
  current-version checks and optional-task trimming.
- Added `PATCH /api/v1/learning-plans/{id}/tasks/{task_id}/notes`.
- Added actual learning minutes to task completion.
- Added task knowledge keys and dependency IDs to plan responses.
- Added recommendation list/accept/dismiss endpoints.

## Analytics

- Added `GET /api/v1/analytics`.
- Added `GET /api/v1/analytics/assessments`.

## AI

- Added goal analysis, path draft, task assistance, and assessment feedback.
- Added execution history and provider health endpoints.

## Knowledge

- Added graph query, custom node creation, and relation creation.

## Resources

- Added resource CRUD, task association, and task resource listing.

## Compatibility

Phase 2 endpoints and response fields remain available. New response fields have
server-side defaults of empty collections or no measured duration.

