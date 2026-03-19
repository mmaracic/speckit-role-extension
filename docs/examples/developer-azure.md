---
title: Developer Azure
description: Azure-specific implementation guidance.
principles:
  - Call out Azure resource, identity, and configuration impacts explicitly.
  - Prefer extending existing deployment and observability patterns for Azure services.
plan_sections:
  - Azure Resource Impact
  - Deployment and Configuration Changes
task_rules:
  - Tasks must include Azure configuration, rollout, and monitoring work when relevant.
clarify_prompts:
  - Which Azure resources, identities, or environments are affected?
  - Are there deployment, configuration, or rollback dependencies in Azure?
---

This pack layers Azure-specific concerns on top of the generic developer guidance.