---
description: "Compile markdown role packs into Spec Kit and Copilot files"
scripts:
  sh: ../../scripts/compile_role_packs.py
  ps: ../../scripts/compile_role_packs.py
---

# Compile Role Packs

Use this command to compile `.role/<role>-<variant>.md` packs into the Spec Kit
constitution, Spec Kit templates, Copilot instructions, and an optional prompt file.
The compiler merges into existing target files when they already exist.

## Prerequisites

1. This extension has been added to the project with `specify extension add`
2. `.specify/extensions/role-pack-compiler/role-pack-compiler-config.yml` exists
3. Role pack files exist under `.role/`
4. Python 3 is available in the environment

## User Input

$ARGUMENTS

## Steps

### Step 1: Load configuration

Read `.specify/extensions/role-pack-compiler/role-pack-compiler-config.yml` and extract:

- `role_packs.directory`
- `selection.active_role`
- `selection.active_variants`
- `compiler.generate_prompt_file`
- `compiler.merge_mode`

Validate that:

- the config file exists
- the configured role directory exists
- `active_role` is set
- at least one variant is set or the command arguments provide them

### Step 2: Run the bundled compiler helper

Run the bundled helper from `.specify/extensions/role-pack-compiler/scripts/compile_role_packs.py`.

Command shape:

```bash
python3 .specify/extensions/role-pack-compiler/scripts/compile_role_packs.py \
  --workspace-root "$PWD" \
  --role-directory "<role_packs.directory>" \
  --role "<selection.active_role>" \
  --variant "generic" \
  --variant "java" \
  --variant "azure" \
  --generate-prompt-file
```

If `compiler.generate_prompt_file` is `false`, use `--no-generate-prompt-file` instead.
If `compiler.merge_mode` is `false`, use `--replace-existing` instead of the default merge behavior.

### Step 3: Summarize the generated outputs

Report which files were generated or updated:

- `.specify/memory/constitution.md`
- `.specify/templates/spec-template.md`
- `.specify/templates/plan-template.md`
- `.specify/templates/tasks-template.md`
- `.github/copilot-instructions.md`
- `.github/prompts/<role>-plan.prompt.md` when enabled and clarify prompts exist

If files already existed, note that the extension replaced or inserted only the managed block.

## Troubleshooting

### `Bundled compiler helper not found`

Re-add the extension from this repository after ensuring `scripts/compile_role_packs.py` exists.

### `Missing <role>-generic.md role pack`

Create the generic role pack before using a variant pack.

### `Missing <role>-<variant>.md role pack`

Create each selected overlay pack before running the compile command.

### `python3: command not found`

Install Python 3 or run the script with the environment's Python executable.

*** Add File: /mnt/c/Projects/speckit-role-extension/commands/validate.md
---
description: "Validate markdown role packs and planned merge targets without writing files"
scripts:
  sh: ../../scripts/compile_role_packs.py
  ps: ../../scripts/compile_role_packs.py
---

# Validate Role Packs

Use this command to validate `.role/<role>-<variant>.md` packs, overlay selection,
and merge targets without updating any project files.

## Prerequisites

1. This extension has been added to the project with `specify extension add`
2. `.specify/extensions/role-pack-compiler/role-pack-compiler-config.yml` exists
3. Role pack files exist under `.role/`
4. Python 3 is available in the environment

## User Input

$ARGUMENTS

## Steps

### Step 1: Load configuration

Read `.specify/extensions/role-pack-compiler/role-pack-compiler-config.yml` and extract:

- `role_packs.directory`
- `selection.active_role`
- `selection.active_variants`
- `compiler.generate_prompt_file`
- `compiler.merge_mode`

### Step 2: Run validation

Run the bundled helper in validation mode:

```bash
python3 .specify/extensions/role-pack-compiler/scripts/compile_role_packs.py \
  --workspace-root "$PWD" \
  --role-directory "<role_packs.directory>" \
  --role "<selection.active_role>" \
  --variant "generic" \
  --variant "java" \
  --validate-only
```

### Step 3: Summarize results

Report:

- which packs were selected and in what order
- whether parsing and merge validation passed
- which target files would be created or updated
- whether prompt generation is enabled

