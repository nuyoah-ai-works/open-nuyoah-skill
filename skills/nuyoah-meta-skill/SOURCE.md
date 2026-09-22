# 来源与许可说明

`nuyoah-meta-skill` 由南鸢 nuyoah 维护。`1.0.0` 是首次公开发行版本；本次整理增加安装说明、许可、来源与版本信息，未改变核心规则、参考合同或门禁脚本。

本项目自己的代码与文档采用 [MIT License](LICENSE)。以下上游项目是设计机制的来源，各自的版权与许可保持不变；本项目的 MIT 许可不替换上游许可。完整上游许可文本与归属保留在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。项目名称只用于说明来源，不表示上游为本项目背书。

## 五个机制来源

来源关系沿用作者的设计记录。下表链接固定到 **2026-09-22 核验时的上游快照**，便于复查其内容和许可；这些快照不是对最初吸收日期或版本的追溯声明。

| 来源 | 采用与未采用的范围 | 上游许可 |
|---|---|---|
| [Yao Meta Skill](https://github.com/yaojingang/yao-meta-skill/blob/f5d8f681372edae1915991e2de0c23dc306dd30f/SKILL.md) | 自然意图对话、可复用任务判断、触发与近邻测试、风险分层及非补偿式验收。未引入上游 CLI、治理平台或运行时依赖。 | [MIT](https://github.com/yaojingang/yao-meta-skill/blob/f5d8f681372edae1915991e2de0c23dc306dd30f/LICENSE) |
| [Dao Skill](https://github.com/gnipbao/dao-skill/blob/1cae835995c0ff4d9a33a6fec82cca0a54b7cd05/SKILL.md) | 根问题诊断、最近已有能力检索、失败证据、保留成功行为、隔离与回滚。未引入品牌化概念体系、SkillBank 或自动传播。 | [MIT](https://github.com/gnipbao/dao-skill/blob/1cae835995c0ff4d9a33a6fec82cca0a54b7cd05/LICENSE) |
| [Anthropic skill-creator](https://github.com/anthropics/skills/blob/34040c9c568585f6929bedeaad110ad08f079624/skills/skill-creator/SKILL.md) | 有 Skill／无 Skill 或旧版基线、真实案例、客观检查与主观验收分开、根据反馈迭代。未分发其评测工作台和脚本。 | [Apache-2.0](https://github.com/anthropics/skills/blob/34040c9c568585f6929bedeaad110ad08f079624/skills/skill-creator/LICENSE.txt) |
| [Superpowers writing-skills](https://github.com/obra/superpowers/blob/5bf4e78011075bcfc0dc295f0724994cd123ee71/skills/writing-skills/SKILL.md) | 用失败暴露规则缺口、最小修改、重测旧失败。未采用所有改动必须执行多轮压力测试的固定门槛。 | [MIT](https://github.com/obra/superpowers/blob/5bf4e78011075bcfc0dc295f0724994cd123ee71/LICENSE) |
| [Matt Pocock writing-for-agents](https://github.com/mattpocock/skills/blob/c55ee46073ed923f86ce59a5eb3b6d895095d1b7/docs/productivity/writing-for-agents.md) | 按需要分层读取、精简无效规则、考虑自动与显式调用的成本。未复制其 Router 或平台配置体系。 | [MIT](https://github.com/mattpocock/skills/blob/c55ee46073ed923f86ce59a5eb3b6d895095d1b7/LICENSE) |

## 采用范围

本包采用上表所列的设计机制，将其组织为中文规则和轻量机械门禁。不随包分发上游 Skill 原件、脚本、模板或评测工作台，也不要求安装这些上游项目。各项目的原始归属和许可文本随包保留。

## 发行关系

公开仓库、课程下载 ZIP 均由作者的统一维护源生成。许可及来源文件随发行包保留；研究下载、会话记录、真实账户资料和临时评测结果不进入安装包。
