# Usage

## Install the extension locally

```bash
specify extension add --dev /path/to/spec-kit-role-extension
```

## Create project config

Copy the config template into the installed extension directory:

```bash
cp .specify/extensions/role-pack-compiler/config-template.yml \
  .specify/extensions/role-pack-compiler/role-pack-compiler-config.yml
```

## Add role packs to the project

Create files such as:

- `.role/developer-generic.md`
- `.role/developer-java.md`
- `.role/architect-generic.md`
- `.role/architect-azure.md`

## Run the command

Use the installed Spec Kit command:

```text
/speckit.role-pack-compiler.validate
/speckit.role-pack-compiler.compile
```

## Configure overlays

Use `active_variants` in the extension config to control overlay order.

```yaml
selection:
  active_role: "developer"
  active_variants:
    - "generic"
    - "java"
    - "azure"
```
