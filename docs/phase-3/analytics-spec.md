# Learning Analytics Specification

## Progress

- Total, completed, in-progress, and remaining current-version tasks.
- Completion rate is completed tasks divided by current-version tasks.
- Stage and path versions remain available in the learning plan response.

## Study Time

- Only `progress_records.actual_minutes` enters time analytics.
- Missing time is not replaced with task estimates.
- Empty time data produces an explicit empty state.

## Assessment and Mastery

- Assessment count comes from persisted stage assessments.
- Knowledge mastery comes only from assessment results, never task completion.
- The latest assessment for a knowledge key determines its displayed status.

## Plan Risk

- Remaining estimated minutes are compared with the weekly budget and target date.
- Risk is labeled `behind`, `on_track`, or `open_ended`.
- Estimates are explicitly described as estimates.

## Limits

- No production aggregation cache exists.
- Large histories currently load through the learning aggregate and need measured
  optimization before high-volume use.

