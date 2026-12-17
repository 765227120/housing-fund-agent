# 人工复核流程

高风险题不能只靠自动评测。当前流程：

```bash
python scripts/verify_sources.py --check-urls   # 检查官方门户可达性
python scripts/build_review_queue.py            # 生成高风险题队列
# 人工打开 data/review/review_queue.csv，填写 reviewer / review_status / notes
python scripts/apply_review.py                  # 汇总 approved / rejected
```

`data/review/review_queue.csv` 字段：

| 字段 | 说明 |
| --- | --- |
| id | 用例 ID |
| category | 类别（资格、风险、金额、边界、矛盾、未知条件） |
| turns | 用户多轮原话 |
| expected / actual | 期望结论 / 系统结论 |
| auto_result | 自动评测 PASS/FAIL |
| reviewer | 复核人 |
| review_status | pending / approved / rejected |
| notes | 复核备注，尤其是政策口径、金额、时限 |

`review_status` 只允许人工填写；脚本不会自动把题目标成 approved。正式提交前至少完成：

- 资格正/反例；
- 风险拒答；
- 金额/到账边界；
- 条件矛盾；
- 未收录城市说明。

复核完成后，`data/review/review_summary.json` 会记录 approved/rejected 数量和 ID。
