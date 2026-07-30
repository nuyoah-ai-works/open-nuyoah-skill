#!/usr/bin/env python3
"""Run dependency-free contract tests for the public Skill."""

import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQ"
    "VR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def run(*args: str, expect: int = 0) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, *args],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != expect:
        raise AssertionError(
            f"expected exit {expect}, got {result.returncode}\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def write_fixture(root: Path, name: str) -> tuple[Path, Path]:
    image = root / f"{name}.png"
    prompt = root / f"{name}.txt"
    image.write_bytes(TINY_PNG)
    prompt.write_text(
        f"生成独立的 {name} 角色资产；不添加故事、署名或其他文字。\n",
        encoding="utf-8",
    )
    return image, prompt


def test_structure() -> None:
    required = [
        ROOT / "SKILL.md",
        ROOT / "agents" / "openai.yaml",
        ROOT / "agents" / "interface.yaml",
        ROOT / "manifest.json",
        ROOT / "references" / "style-system.md",
        ROOT / "references" / "character-assets.md",
        ROOT / "references" / "character-pack.schema.json",
        ROOT / "scripts" / "init_character_pack.py",
        ROOT / "scripts" / "register_character_asset.py",
        ROOT / "scripts" / "set_active_character.py",
        ROOT / "scripts" / "validate_character_pack.py",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    assert not missing, f"missing required files: {missing}"
    assert not (ROOT / "assets" / "characters" / "default").exists()


def test_public_boundary() -> None:
    forbidden = (
        "".join(("nu", "yoah")),
        "\u5357\u9e22",
        "".join(("Ea", "gle")),
        "/" + "Users" + "/",
        "_".join(("source", "".join(("ea", "gle")), "item")),
    )
    scanned = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if path.suffix.lower() not in {".md", ".py", ".json", ".yaml", ".yml", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        if path.name == "manifest.json":
            payload = json.loads(text)
            payload["owner"] = "<public-maintainer>"
            text = json.dumps(payload, ensure_ascii=False)
        for token in forbidden:
            if token.lower() in text.lower():
                scanned.append(f"{path.relative_to(ROOT)}: {token}")
    assert not scanned, f"private markers found: {scanned}"


def test_character_lifecycle() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        project = Path(temporary) / "project"
        project.mkdir()
        identity_image, identity_prompt = write_fixture(Path(temporary), "identity")
        emotion_image, emotion_prompt = write_fixture(Path(temporary), "crying")

        run(
            str(SCRIPTS / "init_character_pack.py"),
            "--project-root",
            str(project),
            "--character-id",
            "my-character",
            "--display-name",
            "我的角色",
        )
        pack = (
            project
            / ".white-block-comic"
            / "characters"
            / "my-character"
        )
        manifest = json.loads((pack / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["style_id"] == "white-block-comic-v1"
        assert manifest["status"] == "draft"

        rejected = run(
            str(SCRIPTS / "register_character_asset.py"),
            "--pack",
            str(pack),
            "--kind",
            "identity",
            "--state",
            "identity-sheet",
            "--label",
            "身份设定页",
            "--version",
            "v1.0.0",
            "--image",
            str(identity_image),
            "--prompt-file",
            str(identity_prompt),
            "--confirmation-note",
            "用户确认采用",
            expect=2,
        )
        assert "explicit user confirmation" in rejected.stderr

        register_identity = [
            str(SCRIPTS / "register_character_asset.py"),
            "--pack",
            str(pack),
            "--kind",
            "identity",
            "--state",
            "identity-sheet",
            "--label",
            "身份设定页",
            "--version",
            "v1.0.0",
            "--image",
            str(identity_image),
            "--prompt-file",
            str(identity_prompt),
            "--confirmed",
            "--confirmation-note",
            "用户确认采用",
        ]
        run(*register_identity)
        run(str(SCRIPTS / "validate_character_pack.py"), str(pack))

        run(
            str(SCRIPTS / "set_active_character.py"),
            "--project-root",
            str(project),
            "--character-id",
            "my-character",
        )
        config = json.loads(
            (project / ".white-block-comic" / "config.json").read_text(
                encoding="utf-8"
            )
        )
        assert config["active_character"] == "my-character"

        run(
            str(SCRIPTS / "register_character_asset.py"),
            "--pack",
            str(pack),
            "--kind",
            "emotion",
            "--state",
            "crying",
            "--label",
            "哭泣",
            "--version",
            "v1.0.0",
            "--image",
            str(emotion_image),
            "--prompt-file",
            str(emotion_prompt),
            "--confirmed",
            "--confirmation-note",
            "用户确认采用",
        )
        run(
            str(SCRIPTS / "validate_character_pack.py"),
            str(pack),
            "--require-emotions",
            "crying",
        )

        duplicate = run(*register_identity, expect=2)
        assert "already exists" in duplicate.stderr


def test_schema_and_evals() -> None:
    schema = json.loads(
        (ROOT / "references" / "character-pack.schema.json").read_text(
            encoding="utf-8"
        )
    )
    triggers = json.loads(
        (ROOT / "evals" / "trigger_cases.json").read_text(encoding="utf-8")
    )
    first_run = json.loads(
        (ROOT / "evals" / "first_run_case.json").read_text(encoding="utf-8")
    )
    assert schema["properties"]["style_id"]["const"] == "white-block-comic-v1"
    assert len(triggers["should_trigger"]) >= 5
    assert len(triggers["should_not_trigger"]) >= 5
    assert "静默使用内置默认角色" in first_run["forbidden_behavior"]


def main() -> int:
    tests = [
        ("structure", test_structure),
        ("public-boundary", test_public_boundary),
        ("character-lifecycle", test_character_lifecycle),
        ("schema-and-evals", test_schema_and_evals),
    ]
    for name, test in tests:
        test()
        print(f"PASS {name}")
    print(f"PASS {len(tests)}/{len(tests)} contract groups")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
