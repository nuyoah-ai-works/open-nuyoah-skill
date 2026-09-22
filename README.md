# 南鸢开源 Skills

南鸢公开维护的 Agent Skills。根据自己的任务选择、下载和使用，也欢迎在许可证允许的范围内修改与复用。

## 获取本文使用的元 Skill

`nuyoah-meta-skill` 用于创建、审查、改进和验证其他 Skill。可以直接带着需求创建，也可以在任务完成且满意后，让它把刚才的方法沉淀成 Skill。

**[下载 nuyoah-meta-skill v1.0.0 ZIP](https://github.com/nuyoah-ai-works/nuyoah-open-skill/releases/download/nuyoah-meta-skill-v1.0.0/nuyoah-meta-skill-v1.0.0.zip)** · **[查看使用说明](skills/nuyoah-meta-skill/README.md)** · **[查看版本发布](https://github.com/nuyoah-ai-works/nuyoah-open-skill/releases/tag/nuyoah-meta-skill-v1.0.0)**

## Skill 目录

| Skill | 用来做什么 | 使用前需要什么 |
|---|---|---|
| [nuyoah-meta-skill](skills/nuyoah-meta-skill) | 根据需求创建 Skill，或沉淀已完成的任务方法；审查、改进和验证 | 支持读取 Skill、保存文件的 Agent；运行机械检查时需要 Python 3.9+ |
| [nuyoah-image-reverse-prompt](skills/nuyoah-image-reverse-prompt) | 把参考图拆成结构字段、参考色卡和中文提示词 | 能读取参考图的 Agent |
| [nuyoah-portrait-character-designer](skills/nuyoah-portrait-character-designer) | 将人物气质转成人脸结构、妆容与中文提示词 | 人物需求或参考图；实际生图需要相应工具 |
| [nuyoah-xiezhen-prompt](skills/nuyoah-xiezhen-prompt) | 编写写真系列、摄影方案与中文提示词 | 画面需求或参考图；实际生图需要相应工具 |
| [codex-image-to-eagle](skills/codex-image-to-eagle) | 把 Codex 生成图连同完整 Prompt 归档到 Eagle | Eagle、Eagle MCP、Node.js 和已有生成图片 |
| [create-white-block-comic](skills/create-white-block-comic) | 建立自己的白色软块角色，创作上下双格漫画 | 主题或素材；需要成图时准备生图工具 |

## 怎样使用

1. 选择一项 Skill。元 Skill 可以直接下载上面的独立 ZIP；其他 Skill 可以通过仓库的 **Code → Download ZIP** 下载后，取出 `skills/` 中对应的文件夹。
2. 按所用 Agent 的导入方式添加这一份 Skill。保留它的 `SKILL.md`、参考资料与脚本的相对位置；只导入所需 Skill 的文件夹。
3. 在新任务中明确调用，并提供当前材料和目标。已有同名 Skill 时，先保留自己修改过的版本，再决定是否替换。

例如：

```text
请使用 nuyoah-meta-skill，帮我创建一个用于整理访谈材料的 Skill。
我会提供访谈记录，希望得到按主题归类、保留出处的结论。
具体流程还没有想清楚，请根据这些需求设计并创建。
```

或者在满意的任务之后：

```text
刚才这个任务的结果我很满意。
请使用 nuyoah-meta-skill，把刚才的做法沉淀成一个可复用的 Skill。
请回看任务过程、我的修改意见和最终认可结果，自行提炼并创建。
```

不同 Agent 的导入入口、脚本运行与工具支持不同。安装后仍需用自己的任务试用；文件齐全不等于所有产品都已验证可用。

## 版本与来源

- 每个 Skill 保持自己的名称和版本；元 Skill 的独立 ZIP 可以直接导入支持压缩包的宿主。
- 本次整合保留了已公开 Skill 的内容、许可证和历史来源。已有独立仓库与旧下载链接继续保留。
- 已有独立 Skill 的 `manifest.json`、README 内历史发行地址用于追溯原版本；本合集目录和新版本入口以本页为准。
- [维护与发行说明](docs/maintenance.md) · [导入版本记录](docs/import-sources.json)

## 许可证

仓库自有代码与文档使用 [MIT License](LICENSE)。各 Skill 的许可证与来源说明见其目录；第三方来源的署名与许可证继续保留。用户输入、生成结果和个人项目资产不属于本仓库；使用模型或工具时还需遵守对应服务的条款。
