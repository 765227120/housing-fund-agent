# 知识来源说明（原型）

当前仓库只包含**示例数据**，用于验证规则、引用和评测流程，不构成政策依据。

## 示例来源

| source_id | 名称 | 类型 | 状态 |
| --- | --- | --- | --- |
| NAT-REG-350-2019 | 住房公积金管理条例 | 行政法规 | 示例条款，待核验 |
| SAMPLE-NAT-LOAN-001 | 未结清公积金贷款的处理 | 示例口径 | 待替换 |
| SAMPLE-NAT-ACCOUNT-001 | 账户冻结的处理 | 示例口径 | 待替换 |
| SAMPLE-BJ-RETIRE-001 | 北京退休销户提取 | 示例口径 | 待替换 |
| SAMPLE-SH-RETIRE-001 | 上海退休销户提取 | 示例口径 | 待替换 |

## 正式提交前必须做

1. 从国家法律法规数据库、中国政府网、住建部、缴存城市公积金中心官网/公开 PDF 获取原文。
2. 在 `data/sources.csv` 登记发布机构、URL、获取时间、文号/版本、生效日期、sha256。
3. 逐条核对 `clauses.jsonl` 和 `facts.jsonl`，把 `status` 从 `sample` 改为 `verified`，记录 `verified_by/at`。
4. 用 `scripts/validate_facts.py` 检查引用是否存在，再跑 `pytest` 和 `eval`。
5. 不采集、不存储身份证号、账号、余额、手机号等个人信息。
