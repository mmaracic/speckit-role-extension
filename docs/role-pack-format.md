# Role Pack Format

Role packs are markdown files stored in `.role/` in the target Spec Kit project.

## Naming

Use `<role>-<variant>.md`.

Examples:

- `developer-generic.md`
- `developer-java.md`
- `architect-generic.md`
- `architect-azure.md`

The compiler always requires the generic pack and merges additional overlays in
the configured order.

Example overlay chains:

- `developer-generic.md`
- `developer-generic.md` + `developer-java.md`
- `architect-generic.md` + `architect-azure.md`
- `developer-generic.md` + `developer-java.md` + `developer-azure.md`

Example files are included in `docs/examples/`.


## Frontmatter

Each role pack starts with YAML frontmatter.

```md
---
title: Developer
description: Core engineering rules for developers.
principles:
  - Prefer extending existing repository patterns over new abstractions.
  - Keep contracts explicit.
spec_sections:
  - Technical Assumptions
  - Engineering Constraints
plan_sections:
  - Component Change Scope
  - Interfaces and Contracts
task_rules:
  - Tasks must be concrete and code-level.
clarify_prompts:
  - What existing components will change?
---
```

## Generated files

The script writes these files into the target project:

- `.specify/memory/constitution.md`
- `.specify/templates/spec-template.md`
- `.specify/templates/plan-template.md`
- `.specify/templates/tasks-template.md`
- `.github/copilot-instructions.md`
- `.github/prompts/<role>-plan.prompt.md` when prompt generation is enabled and
  clarify prompts exist

## Merge behavior

- Scalar values such as `title` and `description` are overridden by the selected
  overlays when present.
- List values are merged in order and de-duplicated.
- Free-form markdown below the frontmatter is ignored by the compiler.

## Existing file merge behavior

- If a target file does not exist, the script creates it.
- If a target file exists and already contains the extension markers, only the
  managed block is replaced.
- If a target file exists without markers, the script appends the managed block
  to the existing file instead of replacing the full file.
