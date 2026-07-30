#!/usr/bin/env python3
"""Register a user-confirmed PNG and full prompt as a versioned asset."""

import argparse
import hashlib
import json
import re
import shutil
import struct
from datetime import datetime, timezone
from pathlib import Path


SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
VERSION_RE = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG: {path}")
    return struct.unpack(">II", header[16:24])


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json_atomic(path: Path, payload: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True)
    parser.add_argument(
        "--kind",
        required=True,
        choices=("identity", "anchor", "emotion"),
    )
    parser.add_argument("--state", required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--confirmed", action="store_true")
    parser.add_argument("--confirmation-note", required=True)
    args = parser.parse_args()

    if not args.confirmed:
        parser.error("registration requires explicit user confirmation: pass --confirmed")
    if not SLUG_RE.fullmatch(args.state):
        parser.error("--state must use lowercase letters, digits, and hyphens")
    if not VERSION_RE.fullmatch(args.version):
        parser.error("--version must look like v1.0.0")
    if not args.label.strip():
        parser.error("--label cannot be empty")
    if not args.confirmation_note.strip():
        parser.error("--confirmation-note cannot be empty")

    root = Path(args.pack).expanduser().resolve()
    manifest_path = root / "manifest.json"
    image_source = Path(args.image).expanduser().resolve()
    prompt_source = Path(args.prompt_file).expanduser().resolve()
    if not manifest_path.is_file():
        parser.error(f"missing manifest: {manifest_path}")
    if not image_source.is_file() or image_source.suffix.lower() != ".png":
        parser.error("formal character assets must be existing PNG files")
    if not prompt_source.is_file():
        parser.error("prompt file is missing")
    prompt_text = prompt_source.read_text(encoding="utf-8").strip()
    if not prompt_text:
        parser.error("prompt file is empty")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        width, height = png_dimensions(image_source)
    except (json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))
    if manifest.get("style_id") != "white-block-comic-v1":
        parser.error("pack style_id is not white-block-comic-v1")

    folder = {
        "identity": "identity",
        "anchor": "anchors",
        "emotion": "emotions",
    }[args.kind]
    asset_relative = f"{folder}/{args.state}-{args.version}.png"
    prompt_relative = f"prompts/{args.kind}-{args.state}-{args.version}.txt"
    asset_target = root / asset_relative
    prompt_target = root / prompt_relative
    if asset_target.exists() or prompt_target.exists():
        parser.error("target version already exists; use a new version")

    if args.kind == "identity":
        slot = manifest.setdefault(
            "identity",
            {"active_version": None, "versions": []},
        )
    else:
        group_name = "anchors" if args.kind == "anchor" else "emotions"
        slot = manifest.setdefault(group_name, {}).setdefault(
            args.state,
            {
                "label": args.label.strip(),
                "active_version": None,
                "versions": [],
            },
        )
    if any(entry.get("version") == args.version for entry in slot.get("versions", [])):
        parser.error("state and version already exist in manifest")

    asset_target.parent.mkdir(parents=True, exist_ok=True)
    prompt_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(image_source, asset_target)
    shutil.copy2(prompt_source, prompt_target)

    entry = {
        "version": args.version,
        "label": args.label.strip(),
        "status": "adopted",
        "asset": asset_relative,
        "prompt": prompt_relative,
        "sha256": sha256(asset_target),
        "width": width,
        "height": height,
        "adopted_at": utc_now(),
        "confirmation_note": args.confirmation_note.strip(),
    }
    slot.setdefault("versions", []).append(entry)
    slot["active_version"] = args.version
    if args.kind != "identity":
        slot["label"] = args.label.strip()
    else:
        manifest["status"] = "adopted"
    manifest["updated_at"] = utc_now()
    write_json_atomic(manifest_path, manifest)
    print(f"registered {args.kind} asset: {asset_relative}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
