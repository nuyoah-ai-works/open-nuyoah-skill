# Public Skill repository rules

## Purpose

This repository publishes the `codex-image-to-eagle` Agent Skill as a standalone, reusable project.

## Structure

- `SKILL.md`: canonical Agent Skill instructions.
- `README.md`: installation, usage, privacy, and troubleshooting for people.
- `agents/`: platform metadata adapters.
- `scripts/`: deterministic archive implementation.
- `LICENSE`: public reuse terms.

## Safety

- Never commit credentials, tokens, account data, private Eagle library data, or machine-specific absolute paths.
- Examples must use placeholders or home-relative paths.
- The script may add items and folders through Eagle MCP, but must not delete or move source images.
- Run dry-run validation before any real Eagle write during development.

## Changes and publishing

- Keep the frontmatter `name` aligned with the repository name.
- Validate JavaScript syntax, CLI help, a dry-run case, and Skill structure before publishing.
- Stage only intended files. Do not force-push.
