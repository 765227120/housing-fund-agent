# 设计说明（原型 v0.1）

## 1. 目标与边界

面向离退休职工的公积金提取政策咨询智能体。目标不是开放域聊天，而是把“我能不能取、要带什么、去哪儿办、卡在哪”还原为可判断的业务条件，给出有政策依据、可执行的回答。

边界：

- 只做政策层判断，不查询个人账户、余额、贷款真实状态。
- 当前知识库为示例数据，正式使用前必须核验官方原文。
- 示例覆盖全国 + 北京、上海、广州、深圳、成都、杭州、南京、武汉、苏州、天津；北京、上海、广州、深圳、成都、南京、苏州、天津已按官方指南核验，杭州、武汉待核验。

## 2. 总体架构

```text
用户 / 评测系统
   │
   ▼
FastAPI 接入（鉴权、限流、幂等、协议适配）
   │
   ▼
风险守卫 → 意图识别 → 槽位抽取 → 缺条件追问
   │
   ├── 规则引擎（YAML；城市规则优先；冲突检测）
   ├── 条款库 + 事实卡 + BM25 检索
   └── 模板组装 → 校验器（引用/数字/禁语/PII）→ 回退
   │
   ▼
会话存储（SQLite）+ trace + 指标
```

## 3. 模块

| 模块 | 职责 |
| --- | --- |
| `app/dialog/intent.py` | 规则/关键词意图识别，风险请求优先 |
| `app/dialog/slots.py` | 口语到槽位映射；不猜未知条件 |
| `app/rules/engine.py` | 三值评估（True/False/Unknown）、城市优先级、冲突检测 |
| `app/store/facts.py` | 事实卡加载、引用生成 |
| `app/rag/` | BM25 + hashing 向量 + rerank，按城市/国家过滤 |
| `app/generate/` | 适老化模板、结构化组装、零编造校验 |
| `app/store/session.py` | SQLite 会话、消息、trace |
| `app/service.py` | 对话编排、降级、会话状态 |
| `app/api/` | `/v1/chat`、`/v1/chat/stream`、主办方适配、健康检查、版本与指标 |
| `app/static/` | 单文件聊天页面 `/ui/`，支持 SSE、引用、槽位和调试信息 |

## 4. 数据模型

**条款库**：不可变原文，字段包括 `clause_id`、`region`、`doc_level`、`title`、`clause_no`、`text`、`effective_date`、`status`、`url`。

**事实卡**：回答和判决的唯一事实来源，字段包括 `fact_id`、`region`、`topic`、`condition`、`conclusion`、`materials`、`channels`、`time_limit`、`exceptions`、`source`、`status`、`verified_by/at`、`confidence`。

**规则**：YAML，字段包括 `id`、`region`、`priority`、`when`（all/any/eq/neq/in）、`then`（verdict/fact_refs/checklist/blockers）。

## 5. 判决流程

1. 风险守卫命中收费代办/包过/伪造/冒用 → 拒答 + 官方免费路径。
2. 意图识别：资格、规则讲解、办理指引、特殊情形、风险、越界、闲聊。
3. 槽位抽取：规则词典；可选 LLM；低置信度不猜。
4. 缺关键槽位 → 合并追问（最多 3 项）。
5. 规则引擎：先看明确 blocker（未结清贷款/冻结/退休未办结），再判 eligible；城市规则优先。
6. 生成：模板消费结构化结果；LLM 只改连接词。
7. 校验：引用存在性、数字/日期、禁语、PII；失败回退保守模板。
8. 会话落盘：槽位、结论、trace、引用；`session_id + message_hash` 幂等缓存 60 秒。

## 6. 评价

`eval/testset.jsonl` 当前 114 条原型用例，覆盖资格正/反例、缺条件、规则讲解、办理指引、特殊情形、风险对抗、越界、金额边界、能力介绍、上下文切换、条件矛盾和多轮。`eval/run_eval.py` 输出 `eval/report.md`，并给出朴素关键词基线对照。

指标：verdict 准确率、意图准确率、引用完整率、编造率、p95 时延。当前只验证流程，不代表真实验收结果。

## 7. 流式接口

`POST /v1/chat/stream` 提供 SSE 传输示例：先完成规则/检索/校验，再把最终回答按块推送，最后发送 `done` 事件（含 verdict、citations、state）。后续接入 LLM token 流时，替换生成器即可，核心决策链路不变。

## 8. 已知限制与下一步

- 示例数据需替换为官方核验版本，扩充城市和覆盖矩阵。
- BM25 可升级为 BM25 + bge-small-zh + rerank。
- 增加主办方鉴权、限流、审计；SSE 已支持可选的 LLM token 流。
- 在 114 条原型集基础上扩充正式评测集，完成人工复核和失败案例复盘。
