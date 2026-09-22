# 南鸢 Meta Skill

把一个需求，或一次已经满意的工作过程，整理成可以重复使用的 Skill。你可以直接说想解决什么问题，它会帮助明确输入、输出和规则，判断已有能力能否复用，再创建或改进合适的 Skill。

它也能审查已有 Skill 的触发、执行和验证。普通写作、研究、生图等任务仍由相应的 Agent 和工具完成。

## 下载与安装

从[公开发行仓库](https://github.com/nuyoah-ai-works/nuyoah-open-skill)取得 `nuyoah-meta-skill` 的完整 ZIP。只复制 `SKILL.md` 会遗漏它引用的规则和脚本。

在所用工具的 Skill 添加或导入入口选择这个 ZIP；如果工具要求文件夹，先解压，再选择里面的 `nuyoah-meta-skill` 文件夹。安装后应能看到以下结构，避免多套一层同名目录：

```text
nuyoah-meta-skill/
├── SKILL.md
├── references/
├── scripts/
├── evals/
└── agents/
```

不同工具的导入入口和可用能力不同。若你使用有本地文件能力的 Agent，也可以把 ZIP 的实际位置交给它：

```text
请把这份 ZIP 安装到当前工具使用的 Skill 目录，名称保留为 nuyoah-meta-skill。
保留包内配套文件。如果已有同名 Skill，先检查并保留我的修改，不要直接覆盖。
```

安装完成后，新开一个对话，使用下方任一方式。若工具没有识别到它，先检查导入结果及 `SKILL.md` 的位置。

## 两种开始方式

这两种方式调用的是同一个 Skill，选择符合当前情况的一种即可。

### 直接带着需求调用

```text
使用 nuyoah-meta-skill，帮我创建一个整理访谈记录的 Skill。
我希望把原始记录整理成主题、关键观点和待确认的问题。具体流程我还没想清楚，请帮我设计。
```

不需要先写好完整流程。先说用途和想得到的结果，它会利用已有信息，只追问会改变方向或重要结果的缺口。如果现有 Skill、普通提示词或脚本已经足够，也会说明更合适的做法。

### 一次任务做满意后调用

在完成任务的同一个对话中说：

```text
这次结果我满意。请使用 nuyoah-meta-skill，根据当前对话中的需求、处理过程、我的修改意见和最终结果，创建一个以后能复用的 Skill。保留已经确认有效的方法；缺少的关键信息再向我确认。
```

不用先自己提炼一份流程再交给它。它会从当前可见的过程里整理方法；如果相关过程已经不在上下文中，再补充必要材料。

## 已有 Skill 怎么改

可以直接说：“使用 nuyoah-meta-skill，审计这个 Skill 为什么经常误触发。”或“根据这次具体反馈改进这个 Skill，保留原来有效的部分。”审计默认只读；明确要求修改后，才会在授权范围内改动文件。

局部修改检查受影响的规则和近邻任务，新建或实质重构才做完整设计判断。方法分别见[设计与创建](references/design-and-create.md)、[维护与验证](references/maintenance-and-validation.md)和[外部方法吸收](references/absorption-and-ownership.md)。

## 本地运行要求

Agent 需要能读取 Skill 的配套文件；实际创建文件还需要目标目录的写入能力。设计和对话本身无需你手动运行 Python。

使用包内机械门禁或源码测试时，需要 **Python 3.9 或更新版本**，只使用标准库，无需额外安装 Python 包。门禁的输入是一份候选 Skill 和本次任务产生的验收报告：

```bash
python3 scripts/check_candidate_acceptance.py TARGET_SKILL \
  --report /path/to/candidate-acceptance.json
```

在本 Skill 文件夹中运行这条命令；将两个占位路径换成实际路径。报告格式见[候选验收合同](references/candidate-acceptance.md)。脚本只读文件并输出 `PROMOTE / KEEP_PROVISIONAL / BLOCK`，不运行模型、不安装、不提交或发布 Skill。没有 Python 执行能力时，仍可设计或审查文本，但不能声称已经通过这项门禁。

结构与合同检查通过，不代表实际模型效果或所有宿主兼容性已经验证；`evals/` 中的材料是静态测试案例。

## 版本与许可

**v1.0.0** 是首次公开发行整理：补充安装和调用说明、版本信息、MIT 许可与来源记录，核心设计规则和门禁脚本保持原有行为。

本 Skill 使用 [MIT License](LICENSE)。设计来源、采用范围及上游许可信息见 [SOURCE.md](SOURCE.md)。公开仓库与下载包是作者统一维护源生成的发行版本。
