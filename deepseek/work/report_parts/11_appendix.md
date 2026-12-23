# 附录 B　可直接采用的模板

> 以下为参考数据契约，不是某一平台的强制格式。实施时需按现有 SCM/CI 调整，但建议保留字段语义与版本信息。

## B.1　Skill 清单示例

```yaml
id: review.security-authz
version: 1.2.0
owner: security-review-guild
backup_owner: appsec-lead
status: advisory            # draft | pilot | advisory | blocking | deprecated
stage: [G1, G2]
risk_tiers: [R0, R1]
purpose: 检查本次 diff 是否引入明显越权或缺失服务端校验
inputs: [diff, changed_files, relevant_policy, acceptance_criteria]
outputs: [sarif-like-findings-json]
supported_hosts: [agent-agnostic-cli, github-pr-comment, gitlab-mr-note]
supported_languages: [java, python, typescript]
dependencies:
  - id: baseline.schema
    range: ">=1.0,<2.0"
model_policy: approved-gateway-only
data_classification: internal-confidential
eval_suite: evals/review/security-authz
eval_result: "pass: point precision 0.97, critical recall 0.96 (holdout v2027.03)"
promotion_record: evals/promotions/review.security-authz-1.2.0.yaml
rollback_to: 1.1.0
last_reviewed: 2027-03-31
changelog: CHANGELOG.md
```

**判断是否“可阻断”**需要的不是 `eval_result: excellent` 这种形容词，而是能回溯到数据版本、样本量、指标和审批记录的客观证据。

## B.2　豁免申请示例

```json
{
  "waiver_id": "WV-2027-00317",
  "rule_id": "coverage.new-code.min-70",
  "rule_version": "2.1.0",
  "scope": {"repo": "orders-api", "branch": "release/2027.04", "merge_request": "!4821"},
  "risk_tier": "R1",
  "reason": "紧急回滚恢复，缺少原变更的部分单测；先恢复服务，再补测试",
  "compensating_controls": ["回滚已验证", "增加生产监控", "上线条目双人复核"],
  "requested_by": "orders-api-oncall",
  "approved_by": "orders-service-owner",
  "ticket": "INC-2027-0198",
  "created_at": "2027-04-02T09:30:00+08:00",
  "expires_at": "2027-04-09T23:59:59+08:00",
  "review_after_incident": true
}
```

## B.3　统一门禁证据事件（最低字段）

```json
{
  "run_id": "run-20270402-000129",
  "repo": "orders-api",
  "commit": "9e6b2d7",
  "stage": "G2",
  "rule_id": "sast.new-code.critical",
  "rule_version": "1.4.2",
  "tool": "scanner-x",
  "tool_version": "2027.03.1",
  "decision": "BLOCK",
  "severity": "high",
  "findings_count": 1,
  "evidence_uri": "artifact://gate-runs/run-20270402-000129/report.json",
  "started_at": "2027-04-02T10:01:03+08:00",
  "finished_at": "2027-04-02T10:04:28+08:00",
  "waiver_id": null
}
```

数据用途：度量执行率、阻断/误报/豁免、P95 时延和规则有效性；不要为了“多一些数据”记录代码全文、密钥或个人身份信息。

# 附录 C　盘点与访谈提纲

## C.1　仓库与工具链（由各仓库 Owner 填写）

1. 仓库名、业务用途、语言/框架、是否为生产系统、最近 12 个月发布频率。
2. 若明天出事，业务影响是什么？按建议的 R0/R1/R2 规则，你觉得是哪一级？为什么？
3. 当前 SCM 的默认分支保护/评审规则是什么？是否有管理员绕过？谁能改 CI 配置？
4. 当前 PR 会跑哪些检查？哪些必需？平均/尾部耗时多少？失败后通常怎么处理？
5. 测试现状：单测/集成/E2E 各多少、稳定性如何、是否统计差异覆盖率、是否能跑变异测试？
6. 安全与依赖：SAST/SCA/密钥/许可证/制品签名/SBOM 中哪些已做、哪些是人工？
7. 上次严重线上缺陷/回滚是什么？根因是什么？如果有门禁，能否提前发现？缺什么证据？
8. 现有 AI 编码工具、模型、Agent 是谁批准使用的？代码、日志、需求是否可能流向外部？有哪些数据边界？

## C.2　规范与 Skills（由资产创建者/团队填写）

1. 名称、所在路径/仓库、当前版本、最后更新时间、Owner 与备份 Owner。
2. 解决什么问题？对应 G0—G5 哪一阶段、哪些语言/风险等级？
3. 谁在实际使用？频率？使用证据是什么（访问、运行、PR 评论、人工反馈）？
4. 有无测试/评测样本、历史结果、已知误报/漏报、失败案例？
5. 它依赖哪个模型/Agent/宿主？模型或宿主升级后如何复测？回退方案？
6. 它是否包含公司敏感信息、个人写法的不可替代知识、外部许可限制？
7. 若要变成“团队资产”，最需要补的是清单、评测、脱敏、接口、文档还是所有权？

## C.3　访谈与抽样（建议 2 周内完成首轮）

- 对每个试点团队：1 次 60 分钟团队负责人访谈 + 3—5 名一线开发者各 30 分钟 + 1 次现场看板/PR 跟走。
- 抽取最近 30 个已合并 PR（含至少 5 个事故/回滚相关）核对：需求、评审、测试、发布证据、实际缺陷；不要只访谈，要看工作产物。
- 以最近 12 个月的缺陷/事故数据做反向抽样，标记“哪个阶段本可发现、缺什么证据/规则”；这直接生成第一批高价值用例。
- 盘点结束后由各团队确认台账；无 Owner、无使用证据、无评测的资产标为“待验证”，不要直接纳入强制门禁。

# 附录 D　术语表

| 术语 | 在本报告中的含义 |
|---|---|
| **门禁（Quality Gate）** | 在特定控制点按明确政策，依据证据对变更作出通过/告警/阻断等判决，并有责任与例外机制；不是单纯运行工具 |
| **必需检查（Required Check）** | SCM/CI 中合并前必须通过的状态检查；由服务端强制，失败时不能正常合并 |
| **规则集（Ruleset）/分支保护** | 对目标分支施加的合并限制，如要求 PR、批准、状态检查、合并队列等 |
| **合并队列（Merge Queue）** | 在合并前按最新目标分支与队列前序变更重新验证，降低并发合并导致的集成失败 |
| **SBOM** | 软件物料清单，列出组成、版本和依赖关系，支持漏洞与供应链追溯 |
| **SLSA** | 软件供应链完整性分级规范，关注来源、构建平台、签名与防篡改；不衡量功能质量 |
| **SAST / DAST / SCA** | 静态应用安全测试 / 动态应用安全测试 / 软件成分分析 |
| **变异测试（Mutation Testing）** | 故意对程序做小改动（变异体），看测试能否抓出来，以衡量断言的实际有效性 |
| **差异覆盖率** | 只计算本次新增或修改代码被测试执行的比例；比对全仓覆盖率更贴近新增风险 |
| **LLM-as-judge** | 用大语言模型按 rubric 替代部分人工评分；必须校准与监控，不能把“像人”当作“正确” |
| **κ（Cohen’s kappa）** | 校正随机一致后的标注者/裁判一致性统计量；仍需结合精确率、召回与样本设计 |
| **影子/观察模式（Shadow）** | 在真实流程中运行新规则但不阻断，只记录结果并比较，用于上线前校准 |
| **告警（Warn/Advisory）** | 提供建议或提示但不阻止合并；必须与阻断型规则区分 |
| **豁免（Waiver）** | 对某条规则在特定范围、限期内正式批准的风险接受；应具名、有补偿控制、可审计 |
| **绕过（Bypass）** | 未经正式流程或未满足必需检查而合入；包括管理员绕过、跳过检查、过期豁免继续使用等 |
| **误报（False Positive）** | 规则报出但被人工确认不是问题；阻断误伤是特指错误阻止合并的情形 |
| **漏报（False Negative）** | 真实问题未被规则发现；严重缺陷逃逸是漏检造成生产影响的子集 |
| **DORA 五项** | 变更前置时间、部署频率、失败部署恢复时间、变更失败率、部署返工率 |
| **变化失败率（CFR）** | 需要立即干预（如回滚、热修、关闭功能）的部署占总部署的比例 |
