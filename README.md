# Spec Kit Role Pack Compiler Extension

This repository is a Spec Kit extension, not a VS Code extension. It provides a
pair of Spec Kit commands that validate and compile role packs from `.role/`
into the Spec Kit and Copilot files that shape normal workflow behavior.

## What it generates

- `.specify/memory/constitution.md`
- `.specify/templates/spec-template.md`
- `.specify/templates/plan-template.md`
- `.specify/templates/tasks-template.md`
- `.github/copilot-instructions.md`
- `.github/prompts/<role>-plan.prompt.md` when clarify prompts exist

## Spec Kit command

- `/speckit.role-pack-compiler.compile`
- `/speckit.role-pack-compiler.validate`

## Extension layout

- `extension.yml`: Spec Kit extension manifest
- `config-template.yml`: Extension configuration template
- `commands/compile.md`: Spec Kit command definition
- `scripts/compile_role_packs.py`: Bundled Python compiler helper
- `docs/`: Extension documentation and examples

## Role pack format

Role packs live under `.role/` and follow the naming convention
`<role>-<variant>.md`.

Examples:

- `.role/developer-generic.md`
- `.role/developer-java.md`
- `.role/architect-generic.md`
- `.role/architect-azure.md`

The compiler always loads `<role>-generic.md` first. Additional overlays are
applied in the order you configure them, for example `generic`, `java`, then `azure`.

Role pack files use YAML frontmatter:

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
  - Are any API, schema, or event contracts changing?
---

Optional free-form notes can live below the frontmatter.
```

## Install locally

```bash
cd /path/to/spec-kit-project
specify extension add --dev /mnt/c/Projects/speckit-role-extension
```

Then copy the generated config template:

```bash
cp .specify/extensions/role-pack-compiler/config-template.yml \
  .specify/extensions/role-pack-compiler/role-pack-compiler-config.yml
```

## Usage

1. Add or update role packs under `.role/`
2. Set `active_role` and `active_variants` in the extension config
3. Run `/speckit.role-pack-compiler.validate`
4. Run `/speckit.role-pack-compiler.compile`

## Development

The compiler helper is a Python script under `scripts/` so the extension stays
close to the documented Spec Kit layout.

```bash
python3 scripts/compile_role_packs.py \
  --workspace-root /path/to/project \
  --role-directory .role \
  --role developer \
  --variant generic \
  --variant java \
  --generate-prompt-file
```

See `docs/role-pack-format.md` for the pack schema and generated file details.
Example role packs live under `docs/examples/`.

Existing Spec Kit files are merged by replacing only the managed block between
the extension markers. Files without that block get the managed block appended.


