---
title: Developer Java
description: Java-specific implementation guidance.
principles:
  - Prefer extending existing Spring or Jakarta module boundaries before creating shared abstractions.
  - Make serialization, schema, and API contracts explicit when touching Java services.
spec_sections:
  - Java Runtime Assumptions
plan_sections:
  - Dependency and Module Impact
task_rules:
  - Tasks must call out configuration, migration, or compatibility updates for Java services when relevant.
clarify_prompts:
  - Which Java modules, services, or packages will change?
  - Are any backward-compatibility constraints required for the Java runtime or public contracts?
---

This pack layers Java-specific concerns on top of the generic developer guidance.
