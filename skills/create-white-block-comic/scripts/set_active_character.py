#!/usr/bin/env python3
"""Set one adopted project-local character pack as active."""

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def write_json_atomic(path: Path, payload: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--character-id", required=True)
    args = parser.parse_args()

    if not SLUG_RE.fullmatch(args.character_id):
        parser.error("--character-id must use lowercase letters, digits, and hyphens")

    project_root = Path(args.project_root).expanduser().resolve()
    state_root = project_root / ".white-block-comic"
    pack = state_root / "characters" / args.character_id
    manifest_path = pack / "manifest.json"
    if not manifest_path.is_file():
        parser.error(f"missing character pack: {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        parser.error(f"invalid character manifest: {error}")

    identity = manifest.get("identity", {})
    active_version = identity.get("active_version")
    matches = [
        entry
        for entry in identity.get("versions", [])
        if entry.get("version") == active_version
        and entry.get("status") == "adopted"
    ]
    if manifest.get("character_id") != args.character_id:
        parser.error("character-id does not match manifest")
    if manifest.get("status") != "adopted" or len(matches) != 1:
        parser.error("character must have one active adopted identity")

    state_root.mkdir(parents=True, exist_ok=True)
    config = {
        "schema_version": "1.0",
        "active_character": args.character_id,
        "pack": f"characters/{args.character_id}",
        "updated_at": utc_now(),
    }
    write_json_atomic(state_root / "config.json", config)
    print(f"active character: {args.character_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
