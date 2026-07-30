#!/usr/bin/env python3
"""Create a project-local character pack without overwriting existing data."""

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--character-id", required=True)
    parser.add_argument("--display-name", required=True)
    args = parser.parse_args()

    if not SLUG_RE.fullmatch(args.character_id):
        parser.error("--character-id must use lowercase letters, digits, and hyphens")
    if not args.display_name.strip():
        parser.error("--display-name cannot be empty")

    project_root = Path(args.project_root).expanduser().resolve()
    root = (
        project_root
        / ".white-block-comic"
        / "characters"
        / args.character_id
    )
    manifest_path = root / "manifest.json"
    if manifest_path.exists() or (root.exists() and any(root.iterdir())):
        parser.error(f"refusing to overwrite a non-empty character pack: {root}")

    for directory in ("identity", "anchors", "emotions", "prompts"):
        (root / directory).mkdir(parents=True, exist_ok=True)

    now = utc_now()
    manifest = {
        "schema_version": "1.0",
        "character_id": args.character_id,
        "display_name": args.display_name.strip(),
        "style_id": "white-block-comic-v1",
        "status": "draft",
        "created_at": now,
        "updated_at": now,
        "identity": {"active_version": None, "versions": []},
        "anchors": {},
        "emotions": {},
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"created character pack: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
