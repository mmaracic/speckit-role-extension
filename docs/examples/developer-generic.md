---
title: Developer
description: Core engineering rules for developers.
principles:
  - Prefer extending existing repository patterns over new abstractions.
  - Keep contracts explicit.
  - Design changes for testability.
  - Define rollout and rollback for risky changes.
  - Add observability for meaningful behavior changes.
spec_sections:
  - Technical Assumptions
  - Engineering Constraints
  - Implementation-Relevant Edge Cases
plan_sections:
  - Component Change Scope
  - Interfaces and Contracts
  - Error Handling
  - Observability
  - Rollout and Rollback
task_rules:
  - Tasks must be concrete and code-level.
  - Tasks must include tests.
  - Tasks must include observability work if relevant.
  - Tasks must include migration, config, or feature-flag work if relevant.
clarify_prompts:
  - What existing components will change?
  - Are any API, schema, or event contracts changing?
  - What are the main failure modes?
  - What tests are required?
  - Is migration or feature-flag rollout required?
---

This pack captures general engineering expectations for implementation work.
