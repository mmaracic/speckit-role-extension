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
