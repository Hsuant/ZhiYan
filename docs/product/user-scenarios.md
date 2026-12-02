# ZhiYan User Scenarios

Status: baseline scenarios only. No end-user business journey is confirmed.

## 1. Developer Starts the Application

**Actor:** ZhiYan developer.

**Goal:** Run the API locally and confirm the foundation is operational.

**Flow:**

1. Activate the project virtual environment.
2. Start the application with Uvicorn.
3. Call `/health/live`.
4. Open API documentation when enabled.

**Success:** The process starts without external services and returns the
expected service identity and version.

## 2. Operator Checks Service Readiness

**Actor:** Local operator or CI job.

**Goal:** Determine whether the application can accept traffic.

**Flow:**

1. Call `/health/ready`.
2. Inspect the response and status code.

**Success:** The service reports ready only when required dependencies are
available. Phase 1 deliberately has no external dependencies.

## 3. Engineer Adds a Business Module

**Actor:** ZhiYan engineer.

**Goal:** Add a confirmed capability without weakening boundaries.

**Preconditions:**

- A product requirement exists.
- The domain model and public contract are reviewed.
- Required architecture decisions are accepted.

**Flow:**

1. Create the module under `src/zhiyan/modules/<name>/`.
2. Define its domain, application, and API boundaries as required.
3. Integrate through the application composition root.
4. Add tests and update contracts.

**Success:** The module is independently testable and does not import another
module's internal implementation.

## 4. Product Owner Defines the First User Journey

**Actor:** ZhiYan product owner.

**Goal:** Replace the provisional product scope with a validated end-user path.

**Outputs required:**

- Problem statement.
- Primary actor and trigger.
- Step-by-step flow.
- Required data and permissions.
- Success and failure conditions.
- Non-functional constraints.

**Success:** The scenario can be traced to requirements and acceptance tests.

This scenario is a discovery activity, not a product feature.

## 5. Future User Scenario Template

Future end-user scenarios must record:

- Actor.
- Trigger and context.
- Intended outcome.
- Preconditions.
- Main flow.
- Error and recovery flows.
- Data accessed or changed.
- Success measure.
- Related requirements.

No fictional end-user scenario will be added before those inputs are confirmed.
