# 原始数据快照

当前原型没有提交官方原文快照。正式提交或上线前：

1. 从国家法律法规数据库、中国政府网、住建部和缴存城市公积金中心官网/公开 PDF 获取原文。
2. 将原始文件放在本目录，按 `data/sources.csv` 登记 source_id、URL、获取时间、文号/版本、生效日期和 sha256。
3. 在 `data/processed/clauses.jsonl` 写入条款原文，`status` 改为 `verified`，`sample` 改为 `false`。
4. 在 `data/processed/facts.jsonl` 更新事实卡，填写 `verified_by` / `verified_at`。
5. 运行 `python scripts/validate_facts.py`、`python scripts/check_coverage.py`、`pytest` 和 `eval/run_eval.py`。

示例数据只用于验证流程，不构成政策依据。
