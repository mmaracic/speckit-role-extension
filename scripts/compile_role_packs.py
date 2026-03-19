#!/usr/bin/env python3
"""Compile markdown role packs into Spec Kit and Copilot files."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Final


GENERIC_VARIANT: Final[str] = "generic"
MARKDOWN_SUFFIX: Final[str] = ".md"
FRONTMATTER_DELIMITER: Final[str] = "---"
CONSTITUTION_PATH: Final[Path] = Path(".specify/memory/constitution.md")
SPEC_TEMPLATE_PATH: Final[Path] = Path(".specify/templates/spec-template.md")
PLAN_TEMPLATE_PATH: Final[Path] = Path(".specify/templates/plan-template.md")
TASKS_TEMPLATE_PATH: Final[Path] = Path(".specify/templates/tasks-template.md")
COPILOT_INSTRUCTIONS_PATH: Final[Path] = Path(".github/copilot-instructions.md")
PROMPTS_DIRECTORY: Final[Path] = Path(".github/prompts")
MARKER_START: Final[str] = "<!-- speckit-role-extension:start -->"
MARKER_END: Final[str] = "<!-- speckit-role-extension:end -->"
DEFAULT_SECTION_TEXT: Final[str] = "[Document role-specific guidance here.]"
FILE_ENCODING: Final[str] = "utf-8"
SECTION_TEXT_BY_NAME: Final[dict[str, str]] = {
    "Technical Assumptions": "[Document implementation-relevant assumptions.]",
    "Engineering Constraints": "[Document engineering constraints affecting implementation.]",
    "Implementation-Relevant Edge Cases": (
        "[List retries, concurrency, partial failures, compatibility concerns, "
        "and unusual flows.]"
    ),
    "Component Change Scope": (
        "[Describe modules, services, packages, files, or repositories likely to change.]"
    ),
    "Interfaces and Contracts": (
        "[Describe API, schema, event, persistence, and integration changes.]"
    ),
    "Error Handling": (
        "[Describe validation, retries, timeouts, fallback behavior, and recovery.]"
    ),
    "Observability": "[Describe logs, metrics, traces, dashboards, and alerts.]",
    "Rollout and Rollback": (
        "[Describe feature flags, staged rollout, migration order, and rollback.]"
    ),
}


@dataclass(frozen=True)
class RolePackData:
    """Structured data parsed from role pack frontmatter."""

    title: str
    description: str
    principles: list[str]
    spec_sections: list[str]
    plan_sections: list[str]
    task_rules: list[str]
    clarify_prompts: list[str]


@dataclass(frozen=True)
class RolePackFile:
    """Parsed role pack file with role and variant identifiers."""

    role: str
    variant: str
    path: Path
    data: RolePackData


@dataclass(frozen=True)
class GeneratedFile:
    """Single generated output file."""

    path: Path
    content: str
    existed: bool


def parse_arguments() -> argparse.Namespace:
    """Parse CLI arguments for role pack compilation and validation."""

    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Compile role packs into Spec Kit files."
    )
    parser.add_argument("--workspace-root", type=Path, required=True)
    parser.add_argument("--role-directory", type=Path, required=True)
    parser.add_argument("--role", type=str, required=True)
    parser.add_argument("--variant", action="append", default=[])
    parser.add_argument(
        "--generate-prompt-file",
        dest="generate_prompt_file",
        action="store_true",
    )
    parser.add_argument(
        "--no-generate-prompt-file",
        dest="generate_prompt_file",
        action="store_false",
    )
    parser.add_argument(
        "--validate-only",
        dest="validate_only",
        action="store_true",
    )
    parser.add_argument(
        "--replace-existing",
        dest="merge_mode",
        action="store_false",
    )
    parser.set_defaults(generate_prompt_file=True, validate_only=False, merge_mode=True)
    return parser.parse_args()


def main() -> int:
    """Run the compiler or validator and print the planned outputs."""

    arguments: argparse.Namespace = parse_arguments()
    workspace_root: Path = arguments.workspace_root.resolve()
    role_directory: Path = workspace_root / arguments.role_directory
    role_packs: list[RolePackFile] = load_role_packs(role_directory=role_directory)
    variants: list[str] = normalize_variants(variants=arguments.variant)
    selected_packs: list[RolePackFile] = select_role_packs(
        role_packs=role_packs,
        role=arguments.role,
        variants=variants,
    )
    compiled_data: RolePackData = merge_role_pack_data(role_packs=selected_packs)
    generated_files: list[GeneratedFile] = render_generated_files(
        workspace_root=workspace_root,
        role=arguments.role,
        data=compiled_data,
        generate_prompt_file=arguments.generate_prompt_file,
        merge_mode=arguments.merge_mode,
    )

    print(f"role={arguments.role}")
    print(f"variants={','.join([role_pack.variant for role_pack in selected_packs])}")
    print(f"mode={'validate' if arguments.validate_only else 'compile'}")
    print(f"merge_mode={'merge' if arguments.merge_mode else 'replace'}")

    if arguments.validate_only:
        for generated_file in generated_files:
            print(
                describe_generated_file(
                    generated_file=generated_file, write_action=False
                )
            )
        return 0

    for generated_file in generated_files:
        generated_file.path.parent.mkdir(parents=True, exist_ok=True)
        generated_file.path.write_text(generated_file.content, encoding=FILE_ENCODING)
        print(describe_generated_file(generated_file=generated_file, write_action=True))

    return 0


def normalize_variants(variants: list[str]) -> list[str]:
    """Normalize overlay order and ensure the generic base pack is present first."""

    normalized_variants: list[str] = []
    seen_variants: set[str] = set()
    for variant_name in [GENERIC_VARIANT, *variants]:
        if variant_name in seen_variants:
            continue
        seen_variants.add(variant_name)
        normalized_variants.append(variant_name)
    return normalized_variants


def load_role_packs(role_directory: Path) -> list[RolePackFile]:
    """Load and parse all markdown role packs from the role directory."""

    if not role_directory.exists():
        raise FileNotFoundError(f"Role directory not found: {role_directory}")

    role_packs: list[RolePackFile] = []
    for role_pack_path in sorted(role_directory.glob(f"*{MARKDOWN_SUFFIX}")):
        content: str = role_pack_path.read_text(encoding=FILE_ENCODING)
        role_packs.append(
            parse_role_pack(role_pack_path=role_pack_path, content=content)
        )
    return role_packs


def parse_role_pack(role_pack_path: Path, content: str) -> RolePackFile:
    """Parse a role pack filename and frontmatter into a typed model."""

    file_name: str = role_pack_path.name.removesuffix(MARKDOWN_SUFFIX)
    name_parts: list[str] = file_name.split("-", maxsplit=1)
    if len(name_parts) != 2 or not name_parts[0] or not name_parts[1]:
        raise ValueError(
            f"Invalid role pack file name '{role_pack_path.name}'. Expected <role>-<variant>.md."
        )

    role: str = name_parts[0]
    variant: str = name_parts[1]
    return RolePackFile(
        role=role,
        variant=variant,
        path=role_pack_path,
        data=parse_frontmatter(content=content),
    )


def parse_frontmatter(content: str) -> RolePackData:
    """Parse the supported YAML-like frontmatter structure."""

    normalized_content: str = content.replace("\r\n", "\n")
    parts: list[str] = normalized_content.split(FRONTMATTER_DELIMITER, maxsplit=2)
    if len(parts) < 3 or parts[0].strip():
        raise ValueError("Role pack files must start with YAML frontmatter.")

    scalar_values: dict[str, str] = {}
    list_values: dict[str, list[str]] = {}
    current_list_key: str | None = None
    for raw_line in parts[1].splitlines():
        line: str = raw_line.rstrip()
        trimmed_line: str = line.strip()

        if not trimmed_line:
            continue

        if trimmed_line.startswith("- "):
            if current_list_key is None:
                raise ValueError(f"List item '{trimmed_line}' is missing a parent key.")
            list_values.setdefault(current_list_key, []).append(
                trimmed_line[2:].strip()
            )
            continue

        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"Invalid frontmatter line '{line}'.")

        normalized_key: str = key.strip()
        normalized_value: str = value.strip()
        if not normalized_value:
            current_list_key = normalized_key
            list_values.setdefault(current_list_key, [])
            continue

        current_list_key = None
        scalar_values[normalized_key] = strip_quotes(value=normalized_value)

    return RolePackData(
        title=scalar_values.get("title", ""),
        description=scalar_values.get("description", ""),
        principles=list_values.get("principles", []),
        spec_sections=list_values.get("spec_sections", []),
        plan_sections=list_values.get("plan_sections", []),
        task_rules=list_values.get("task_rules", []),
        clarify_prompts=list_values.get("clarify_prompts", []),
    )


def strip_quotes(value: str) -> str:
    """Strip matching wrapping quotes from a scalar frontmatter value."""

    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def select_role_packs(
    role_packs: list[RolePackFile], role: str, variants: list[str]
) -> list[RolePackFile]:
    """Select the generic pack and optional overlay packs for the requested role."""

    matching_packs: list[RolePackFile] = [
        role_pack for role_pack in role_packs if role_pack.role == role
    ]
    selected_packs: list[RolePackFile] = []
    for variant_name in variants:
        matched_pack: RolePackFile | None = next(
            (
                role_pack
                for role_pack in matching_packs
                if role_pack.variant == variant_name
            ),
            None,
        )
        if matched_pack is None:
            raise FileNotFoundError(f"Missing {role}-{variant_name}.md role pack.")
        selected_packs.append(matched_pack)
    return selected_packs


def merge_role_pack_data(role_packs: list[RolePackFile]) -> RolePackData:
    """Merge role pack data in order while preserving list order and uniqueness."""

    merged_data: RolePackData = role_packs[0].data
    for role_pack in role_packs[1:]:
        merged_data = RolePackData(
            title=role_pack.data.title or merged_data.title,
            description=role_pack.data.description or merged_data.description,
            principles=merge_unique(merged_data.principles, role_pack.data.principles),
            spec_sections=merge_unique(
                merged_data.spec_sections, role_pack.data.spec_sections
            ),
            plan_sections=merge_unique(
                merged_data.plan_sections, role_pack.data.plan_sections
            ),
            task_rules=merge_unique(merged_data.task_rules, role_pack.data.task_rules),
            clarify_prompts=merge_unique(
                merged_data.clarify_prompts,
                role_pack.data.clarify_prompts,
            ),
        )
    return merged_data


def merge_unique(base_items: list[str], override_items: list[str]) -> list[str]:
    """Merge two lists while removing duplicates and preserving order."""

    merged_items: list[str] = []
    seen_items: set[str] = set()
    for item in [*base_items, *override_items]:
        if item in seen_items:
            continue
        seen_items.add(item)
        merged_items.append(item)
    return merged_items


def render_generated_files(
    workspace_root: Path,
    role: str,
    data: RolePackData,
    generate_prompt_file: bool,
    merge_mode: bool,
) -> list[GeneratedFile]:
    """Render and merge the generated output files for the selected role packs."""

    generated_files: list[GeneratedFile] = [
        build_generated_file(
            path=workspace_root / CONSTITUTION_PATH,
            managed_content=render_constitution(role=role, data=data),
            merge_mode=merge_mode,
        ),
        build_generated_file(
            path=workspace_root / SPEC_TEMPLATE_PATH,
            managed_content=render_spec_template(data=data),
            merge_mode=merge_mode,
        ),
        build_generated_file(
            path=workspace_root / PLAN_TEMPLATE_PATH,
            managed_content=render_plan_template(data=data),
            merge_mode=merge_mode,
        ),
        build_generated_file(
            path=workspace_root / TASKS_TEMPLATE_PATH,
            managed_content=render_tasks_template(data=data),
            merge_mode=merge_mode,
        ),
        build_generated_file(
            path=workspace_root / COPILOT_INSTRUCTIONS_PATH,
            managed_content=render_copilot_instructions(data=data),
            merge_mode=merge_mode,
        ),
    ]

    if generate_prompt_file and data.clarify_prompts:
        prompt_path: Path = (
            workspace_root / PROMPTS_DIRECTORY / f"{role}-plan.prompt.md"
        )
        generated_files.append(
            build_generated_file(
                path=prompt_path,
                managed_content=render_prompt_file(role=role, data=data),
                merge_mode=merge_mode,
            )
        )

    return generated_files


def build_generated_file(
    path: Path, managed_content: str, merge_mode: bool
) -> GeneratedFile:
    """Build a generated file description using merge or replace behavior."""

    existed: bool = path.exists()
    if not existed:
        return GeneratedFile(path=path, content=managed_content, existed=False)

    existing_content: str = path.read_text(encoding=FILE_ENCODING)
    if not merge_mode:
        return GeneratedFile(path=path, content=managed_content, existed=True)

    merged_content: str = merge_managed_block(
        existing_content=existing_content,
        managed_content=managed_content,
    )
    return GeneratedFile(path=path, content=merged_content, existed=True)


def merge_managed_block(existing_content: str, managed_content: str) -> str:
    """Merge managed content into an existing file using extension markers."""

    if MARKER_START in existing_content and MARKER_END in existing_content:
        start_index: int = existing_content.index(MARKER_START)
        end_index: int = existing_content.index(MARKER_END) + len(MARKER_END)
        replacement_content: str = managed_content.strip()
        merged_content: str = (
            existing_content[:start_index].rstrip()
            + "\n\n"
            + replacement_content
            + "\n"
            + existing_content[end_index:].lstrip("\n")
        )
        return merged_content.rstrip() + "\n"

    stripped_existing_content: str = existing_content.rstrip()
    if len(stripped_existing_content) == 0:
        return managed_content
    return stripped_existing_content + "\n\n" + managed_content


def describe_generated_file(generated_file: GeneratedFile, write_action: bool) -> str:
    """Describe the file action for validation or execution output."""

    if not generated_file.existed:
        state: str = "create"
    elif write_action:
        state = "update"
    else:
        state = "would-update"
    return f"{state}:{generated_file.path}"


def render_constitution(role: str, data: RolePackData) -> str:
    """Render the Spec Kit constitution file body."""

    heading: str = f"## {data.title or role} Engineering Rules"
    principle_lines: list[str] = [f"- {principle}" for principle in data.principles]
    return "\n".join([MARKER_START, heading, "", *principle_lines, MARKER_END, ""])


def render_spec_template(data: RolePackData) -> str:
    """Render the spec template with role-driven sections."""

    return "\n".join(
        [MARKER_START, render_sections(data.spec_sections), MARKER_END, ""]
    )


def render_plan_template(data: RolePackData) -> str:
    """Render the plan template with role-driven planning sections."""

    return "\n".join(
        [MARKER_START, render_sections(data.plan_sections), MARKER_END, ""]
    )


def render_tasks_template(data: RolePackData) -> str:
    """Render the tasks template with role-driven task sections."""

    task_rule_lines: list[str] = [f"> {task_rule}" for task_rule in data.task_rules]
    return "\n".join(
        [
            MARKER_START,
            *task_rule_lines,
            "",
            "## Implementation Tasks",
            "- [ ] ...",
            "",
            "## Test Tasks",
            "- [ ] ...",
            "",
            "## Observability / Operations Tasks",
            "- [ ] ...",
            "",
            "## Rollout / Migration Tasks",
            "- [ ] ...",
            MARKER_END,
            "",
        ]
    )


def render_copilot_instructions(data: RolePackData) -> str:
    """Render always-on Copilot instructions for the compiled role guidance."""

    instruction_lines: list[str] = [*data.principles]
    if data.plan_sections:
        instruction_lines.append(
            f"When proposing implementation work, cover {', '.join(data.plan_sections)}."
        )
    if data.clarify_prompts:
        instruction_lines.append(
            "Clarify missing information with prompts such as: "
            + " | ".join(data.clarify_prompts)
            + "."
        )
    return "\n".join(
        [
            MARKER_START,
            "## Role Guidance",
            *[f"- {instruction_line}" for instruction_line in instruction_lines],
            MARKER_END,
            "",
        ]
    )


def render_prompt_file(role: str, data: RolePackData) -> str:
    """Render an optional prompt file for role-specific planning."""

    return "\n".join(
        [
            "---",
            "mode: agent",
            f"description: Produce a {role}-ready implementation plan for the current Spec Kit feature",
            "---",
            "",
            "Use the current specification and repository instructions.",
            "",
            MARKER_START,
            "Produce a plan with these sections:",
            *[f"- {section_name}" for section_name in data.plan_sections],
            "",
            "Also answer:",
            *[f"- {clarify_prompt}" for clarify_prompt in data.clarify_prompts],
            MARKER_END,
            "",
        ]
    )


def render_sections(section_names: list[str]) -> str:
    """Render markdown sections using known or default placeholder text."""

    section_blocks: list[str] = []
    for section_name in section_names:
        section_text: str = SECTION_TEXT_BY_NAME.get(section_name, DEFAULT_SECTION_TEXT)
        section_blocks.append(f"## {section_name}\n{section_text}\n")
    return "\n".join(section_blocks).rstrip()


if __name__ == "__main__":
    raise SystemExit(main())
