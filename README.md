# 离退休公积金提取政策咨询智能体（原型）

代码仓库：https://gitee.com/a765227120/housing-fund-agent
GitHub 镜像：https://github.com/765227120/housing-fund-agent
容器镜像：ghcr.io/765227120/housing-fund-agent:latest

国数立方・数据资源开发利用共创平台参赛原型，团队：boomTeam。当前版本：v0.3.0。

> **重要**：当前 `data/` 下的政策条款、事实卡和规则均为**示例数据**，用于验证流程、规则和评测，不构成政策依据。示例覆盖全国 + 北京、上海、广州、深圳、成都、杭州、南京、武汉、苏州、天津；西安用于验证“城市未收录”分支。正式提交或上线前，必须逐条对照国家法律法规数据库、缴存城市公积金中心官网/官方指南核验，并替换 `data/sources.csv`、`data/processed/clauses.jsonl`、`data/processed/facts.jsonl`、`data/rules/*.yaml`。

## 它解决什么

退休职工问“我能不能取、要带什么、去哪儿办、卡在哪”，系统把口语问题还原成可判断的业务条件，用规则引擎做资格判决，用条款库/事实卡提供可引用的事实，LLM 只负责意图、槽位和语言组织（默认关闭，纯规则模式也可运行）。

核心设计：

- **规则判决，LLM 不判决**：资格结论由 YAML 规则给出，可单测、可审计。
- **双层知识**：条款库保留不可变原文；事实卡原子化并带 `fact_id` 回链。
- **三态结论**：符合 / 不符合 / 暂无法判断（缺条件或城市未收录）。
- **零编造守卫**：引用存在性、数字/日期一致性、禁语、PII 等校验，失败回退保守模板。
- **可降级**：默认无 LLM，规则 + 检索 + 模板即可跑；LLM 不可用不影响核心资格题。
- **不查个人账户**：只做政策层判断，不接触身份证号、账号、余额。
- **幂等**：同一 session 连续重复请求 60 秒缓存，重复请求不重复落会话。
- **上下文**：跟踪 `pending_slots` / `unknown_slots`，不把无关问题套用旧结论；用户回答“不清楚”时给条件分支，不反复追问。
- **边界控制**：金额问题不承诺具体金额；越界查询个人账户直接拒答；收费代办/包过/伪造/冒用先拦截。
- **安全**：会话内容做 PII 脱敏；按 session 限流；响应带 `X-Trace-Id`。
- **评测**：114 条原型自测集、36 项单测、朴素关键词基线和同模型基线脚本；高风险题有人工复核队列。
- **检索**：BM25 + hashing 向量 + 轻量 rerank，支持 `RETRIEVAL_MODE=hybrid|bm25|vector`。
- **流式**：SSE 支持 `meta/delta/done`；配置 LLM 后，解释类回答可走真实 token 流，校验失败自动回退模板。

## 快速开始

```bash
cd housing-fund-agent
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --host 0.0.0.0 --port 8000
```

打开 `http://127.0.0.1:8000/ui/` 使用聊天验证页面；`http://127.0.0.1:8000/docs` 查看接口。

前端页面是单文件 `app/static/index.html`，不依赖构建工具，支持 SSE 流式、引用折叠、槽位和调试信息。

### 对话示例

```bash
curl -s http://127.0.0.1:8000/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"demo-1","message":"我在北京，已经办完退休了，没有贷款，账户封存，能取吗？"}'
```

返回结构：

```json
{
  "session_id": "demo-1",
  "reply": "按您提供的信息，可以先按 北京 退休销户提取准备。...",
  "verdict": "eligible",
  "citations": [
    {
      "doc_id": "SAMPLE-BJ-RETIRE-001",
      "title": "北京退休销户提取（示例）",
      "clause": "示例口径",
      "sample": true
    }
  ],
  "state": {"slots": {"city": {"value": "beijing"}}},
  "trace_id": "...",
  "mode": "degraded"
}
```

流式示例：

```bash
curl -N http://127.0.0.1:8000/v1/chat/stream \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"demo-stream","message":"北京，退休了，没贷款，账户封存，能取吗？"}'
```

其他接口：

- `POST /v1/chat/stream`：SSE 流式返回（先处理完再分块推送，后续可替换为 LLM token 流）。
- `POST /v1/session/{session_id}/reset`：重置会话。
- `POST /v1/organizer/chat`：主办方字段适配（`message`/`query`/`content`，`session_id`/`sessionId`）。
- `GET /healthz`、`GET /readyz`、`GET /metrics`、`GET /v1/version`。

## 处理链路

```text
用户消息
  → 风险守卫（收费代办/包过/伪造/冒用）
  → 意图识别
  → 槽位抽取（规则词典；可选 LLM）
  → 缺关键槽位？追问（最多 3 项）
  → 规则引擎（城市规则优先于国家规则）
  → 事实卡 / 条款引用
  → 适老化模板组装
  → 校验器（引用、数字、禁语、PII）
  → 结构化结果 + 会话落盘
```

## 目录

```text
app/
  api/            FastAPI 路由与主办方适配
  dialog/         意图识别、槽位抽取
  rules/          YAML 规则加载、三值评估、冲突检测
  rag/            纯 Python BM25 检索（条款库）
  generate/       模板、组装、零编造校验
  store/          事实卡、SQLite 会话
  llm/            OpenAI 兼容的可选客户端
data/
  processed/      clauses.jsonl / facts.jsonl
  rules/          national.yaml / beijing.yaml / shanghai.yaml
  sources.csv     来源登记（需替换）
  coverage.csv    覆盖矩阵（需扩充）
eval/             110 条原型自测集、基线报告、人工复核队列
postman/          Postman collection（健康检查、资格、多轮、SSE）
scripts/          validate_facts / check_coverage / build_index / smoke_test
tests/            pytest 单测
```

## 测试与自测

```bash
python scripts/validate_facts.py
python scripts/check_coverage.py
python scripts/verify_sources.py --check-urls
python scripts/build_review_queue.py
python scripts/run_baseline.py --mode stub
python scripts/smoke_test.py
pytest -q
python eval/run_eval.py
```

`eval/run_eval.py` 会生成 `eval/report.md`。当前 114 条用例只验证流程和规则，不代表真实验收指标；报告同时给出朴素关键词基线的对照。

## 替换示例数据

1. 按 `data/sources.csv` 登记来源：发布机构、URL、获取时间、文号/版本、生效日期、sha256。
2. 把条款原文写入 `data/processed/clauses.jsonl`，`status` 改为 `verified`，`sample` 改为 `false`。
3. 把事实卡写入 `data/processed/facts.jsonl`，每个事实绑定 `source.clause_id`，填写 `verified_by` / `verified_at`。
4. 在 `data/rules/*.yaml` 增加城市规则；运行 `python scripts/validate_facts.py`，冲突会直接报错。
5. 扩充 `data/colloquial_map.yaml` 和 `eval/testset.jsonl`，再跑 `pytest` / `eval`。

## 启用 LLM（可选）

```bash
export LLM_ENABLED=true
export LLM_BASE_URL=http://127.0.0.1:8001/v1
export LLM_API_KEY=...
export LLM_MODEL=Qwen2.5-7B-Instruct
```

LLM 只用于槽位抽取/意图补充和语言组织；政策事实仍由事实卡和规则提供，校验器照常执行。默认关闭，保证无外网/无模型环境也能演示核心资格题。

## Docker

```bash
docker build -t housing-fund-agent .
docker run --rm -p 8000:8000 -v $(pwd)/data:/app/data housing-fund-agent
```

## 已知边界

- 覆盖全国 + 北京、上海、广州、深圳、成都、杭州示例口径；其他城市走全国通用规则并明确“未收录城市细则”。
- 当前为原型样例，未接真实账户系统；金额、到账时间等只能给边界说明，不能给具体承诺。
- 无法核验用户真实账户状态、贷款状态和余额；结论是政策层判断，不是公积金中心审批结果。
- 示例数据不是法规原文；正式使用前必须人工核验。
- 默认不做向量检索/rerank；政策语料规模小时 BM25 足够，后续可按方案接 `bge-small-zh`。
- 生产部署需要补充鉴权、限流、审计、监控和密钥管理。
