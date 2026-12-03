# Learning Resource Management

## Data

Resources include owner, title, description, type, URL, source, language,
difficulty, knowledge keys, verification state, and timestamps. Tasks and
resources have a many-to-many association with owner and plan/task context.

Supported types: article, document, video, course, book, and personal note.

## Safety

- URLs accept only HTTP or HTTPS.
- Credentials in URLs are rejected.
- Localhost, `.local`, private, loopback, link-local, reserved, and multicast IP
  targets are rejected.
- The application never fetches a URL or executes uploaded content.
- Unreviewed resources are labeled `unverified`.

## Authorization

Resource creation, listing, deletion, linking, and unlinking are owner-scoped.
Task association verifies that the task belongs to the requesting user's plan.

