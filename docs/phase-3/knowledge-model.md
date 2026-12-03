# Knowledge Model

## Separation

- Knowledge structure: reusable nodes and prerequisite/related relationships.
- Learning path: a user-specific ordered plan derived from goals and context.
- Learning journey: progress, assessments, recommendations, and adjustments.

## Nodes

Knowledge nodes include stable UUID and key, owner, name, description, topic,
difficulty, objectives, verification method, source, version, and timestamps.
The built-in Python catalog is first-party curated content identified by stable
UUIDv5 keys.

## Relations

Supported types are prerequisite, related, contains, and extends. Prerequisite
and contains relations are validated as directed acyclic graphs in the
application service. Database constraints prevent duplicate owner relationships.

## Limits

- User-facing custom-node creation API exists, but no full knowledge editor UI is
  included.
- Large graph visualization and cross-topic graph import remain future work.

