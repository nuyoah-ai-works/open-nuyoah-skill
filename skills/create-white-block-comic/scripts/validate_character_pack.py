#!/usr/bin/env python3
"""Validate character-pack files, hashes, dimensions, and active versions."""

import argparse
import hashlib
import json
import struct
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", header[16:24])


def safe_child(root: Path, relative: object) -> Path:
    candidate = (root / str(relative or "")).resolve()
    candidate.relative_to(root)
    return candidate


def validate_slot(root: Path, name: str, slot: dict, errors: list[str]) -> None:
    versions = slot.get("versions")
    active = slot.get("active_version")
    if not isinstance(versions, list) or not versions:
        errors.append(f"{name}: no adopted versions")
        return
    matches = [entry for entry in versions if entry.get("version") == active]
    if len(matches) != 1:
        errors.append(f"{name}: active_version must resolve to one entry")
    for entry in versions:
        prefix = f"{name}/{entry.get('version', '?')}"
        if entry.get("status") != "adopted":
            errors.append(f"{prefix}: status must be adopted")
        try:
            asset = safe_child(root, entry.get("asset"))
            prompt = safe_child(root, entry.get("prompt"))
        except ValueError:
            errors.append(f"{prefix}: asset or prompt escapes the pack")
            continue
        if not asset.is_file():
            errors.append(f"{prefix}: missing asset")
            continue
        if not prompt.is_file() or not prompt.read_text(encoding="utf-8").strip():
            errors.append(f"{prefix}: missing or empty prompt")
        try:
            width, height = png_dimensions(asset)
        except ValueError:
            errors.append(f"{prefix}: asset is not a PNG")
            continue
        if [width, height] != [entry.get("width"), entry.get("height")]:
            errors.append(f"{prefix}: dimensions do not match manifest")
        if sha256(asset) != entry.get("sha256"):
            errors.append(f"{prefix}: sha256 does not match manifest")
        if not str(entry.get("confirmation_note", "")).strip():
            errors.append(f"{prefix}: confirmation note is missing")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pack")
    parser.add_argument("--require-emotions", default="")
    parser.add_argument("--require-anchors", default="")
    args = parser.parse_args()

    root = Path(args.pack).expanduser().resolve()
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        print(f"FAIL: missing manifest {manifest_path}")
        return 1
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"FAIL: invalid manifest JSON: {error}")
        return 1

    errors: list[str] = []
    if manifest.get("schema_version") != "1.0":
        errors.append("unsupported schema_version")
    if manifest.get("style_id") != "white-block-comic-v1":
        errors.append("unsupported style_id")
    if manifest.get("status") != "adopted":
        errors.append("pack status must be adopted")
    if not manifest.get("character_id") or not manifest.get("display_name"):
        errors.append("missing character identity metadata")
    validate_slot(root, "identity", manifest.get("identity", {}), errors)

    anchors = manifest.get("anchors", {})
    if not isinstance(anchors, dict):
        errors.append("anchors must be an object")
        anchors = {}
    for state, slot in anchors.items():
        validate_slot(root, f"anchor:{state}", slot, errors)
    for state in (
        item.strip()
        for item in args.require_anchors.split(",")
        if item.strip()
    ):
        if state not in anchors:
            errors.append(f"required anchor is missing: {state}")

    emotions = manifest.get("emotions", {})
    if not isinstance(emotions, dict):
        errors.append("emotions must be an object")
        emotions = {}
    for state, slot in emotions.items():
        validate_slot(root, f"emotion:{state}", slot, errors)
    for state in (
        item.strip()
        for item in args.require_emotions.split(",")
        if item.strip()
    ):
        if state not in emotions:
            errors.append(f"required emotion is missing: {state}")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print(
        f"PASS: {manifest['character_id']} "
        f"(identity locked, {len(anchors)} anchors, "
        f"{len(emotions)} emotions)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
