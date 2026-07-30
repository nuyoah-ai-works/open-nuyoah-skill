# 角色资产协议

## 项目目录

所有用户资产保存在当前项目，不写入 Skill 安装目录：

```text
.white-block-comic/
├── config.json
└── characters/
    └── my-character/
        ├── manifest.json
        ├── identity/
        ├── anchors/
        ├── emotions/
        └── prompts/
```

`config.json` 只保存当前 active character。`manifest.json` 保存角色资产版本与验证信息。

## 三类资产

- `identity`：全身主身份，同一时间只有一个 active version。
- `anchor`：近景、头肩或特定结构的补充锚点，不替代 identity。
- `emotion`：围绕固定身份记录的长期情绪状态。

每个正式资产必须同时具有独立 PNG 和实际使用的完整 Prompt。

## 创建角色包

在 Skill 目录执行：

```bash
python3 scripts/init_character_pack.py \
  --project-root "/path/to/project" \
  --character-id "my-character" \
  --display-name "我的角色"
```

候选图片保存在角色包外。用户明确确认后登记：

```bash
python3 scripts/register_character_asset.py \
  --pack "/path/to/project/.white-block-comic/characters/my-character" \
  --kind identity \
  --state identity-sheet \
  --label "身份设定页" \
  --version "v1.0.0" \
  --image "/path/to/identity.png" \
  --prompt-file "/path/to/identity-prompt.txt" \
  --confirmed \
  --confirmation-note "用户确认采用"
```

首次 identity 登记成功后启用角色：

```bash
python3 scripts/set_active_character.py \
  --project-root "/path/to/project" \
  --character-id "my-character"
```

## 登记锚点或情绪

使用相同登记脚本，把 `--kind` 改为 `anchor` 或 `emotion`，并给出稳定的 `--state`：

```bash
python3 scripts/register_character_asset.py \
  --pack "/path/to/project/.white-block-comic/characters/my-character" \
  --kind emotion \
  --state crying \
  --label "过度哭泣" \
  --version "v1.0.0" \
  --image "/path/to/crying.png" \
  --prompt-file "/path/to/crying-prompt.txt" \
  --confirmed \
  --confirmation-note "用户确认采用"
```

## 验证

```bash
python3 scripts/validate_character_pack.py \
  "/path/to/project/.white-block-comic/characters/my-character"
```

需要指定资产时：

```bash
python3 scripts/validate_character_pack.py \
  "/path/to/project/.white-block-comic/characters/my-character" \
  --require-anchors closeup \
  --require-emotions calm,crying
```

## 版本原则

- `state + version` 不可覆盖；修改后登记新版本。
- 每个 slot 的 `active_version` 只指向最近确认采用的版本。
- 未确认候选不得写入正式角色包。
- Prompt-only 输出不得登记为图片资产。
- 验证通过只证明文件、尺寸、哈希和清单一致，不证明审美或跨故事一致性。
