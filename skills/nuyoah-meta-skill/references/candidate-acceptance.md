# 轻量候选验收执行门禁

候选拟标记 `ACCEPTED`、迁入正式真源或进入后续提交发布流程前，使用标准库脚本检查可机械判断的条件：

```bash
python3 scripts/check_candidate_acceptance.py TARGET_SKILL \
  --report /path/to/candidate-acceptance.json
```

脚本严格只读，只把 JSON 决策写到标准输出。它不运行模型、不判断专家结论是否真实，也不修改、安装、提交或发布候选；需要留档时由外层任务把标准输出保存到候选目录之外。每个验证层级、真实案例和基线的 `evidence` 必须指向可读的本地证据文件；相对路径以验收报告所在目录解析。

风险与最低要求：

| 风险 | 必需层级 | 最低证据状态 | 额外机械证据 |
|---|---|---|---|
| `LOW` | L0、L1、L2 | `BEHAVIOR_VERIFIED` | 至少一个真实或用户提供案例 |
| `MEDIUM` | L0、L1、L2、L4 | `BEHAVIOR_VERIFIED` | 案例、`OBSERVED/PROVIDED` 基线与回归 |
| `HIGH` | L0–L4 | `REAL_WORLD_VERIFIED` | 案例、基线、停止条件和回滚条件 |

最小报告合同：

```json
{
  "schema_version": 1,
  "candidate_name": "example-skill",
  "risk_level": "MEDIUM",
  "requested_enablement": "ACCEPTED",
  "evidence_state": "BEHAVIOR_VERIFIED",
  "validation_levels": {
    "L0_structure": {"status": "PASS", "evidence": ["evidence/structure.json"]},
    "L1_routing": {"status": "PASS", "evidence": ["evidence/routing.json"]},
    "L2_behavior": {"status": "PASS", "evidence": ["evidence/behavior.json"]},
    "L4_regression": {"status": "PASS", "evidence": ["evidence/regression.json"]}
  },
  "observed_case_evidence": ["evidence/observed-case.json"],
  "baseline": {"status": "OBSERVED", "evidence": ["evidence/baseline.json"]},
  "stop_conditions": [],
  "rollback_conditions": [],
  "external_actions_not_taken": ["未安装、提交或推送"]
}
```

输出只允许：

- `PROMOTE`：所有当前风险要求的机械条件满足，可以进入人工确认或正式迁移的下一步。
- `KEEP_PROVISIONAL`：没有已证实失败，但缺少必需证据、存在 `PARTIAL/UNVERIFIED` 或证据状态不足；保持候选。
- `BLOCK`：候选身份/报告无效，或必需层级存在明确 `FAIL`；不得迁移。

门禁采用非补偿逻辑：某个必需层级失败，不能由其他层级的数量、总分或自报 `ACCEPTED` 抵消。`PASS_SCOPED` 必须同时记录该层的 `scope`。脚本只验证证据声明的完整性；Agent 仍需回读引用产物，不能让伪造路径或空泛文字通过实质评审。
