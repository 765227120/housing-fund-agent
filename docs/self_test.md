# 自测说明（原型）

## 运行

```bash
python scripts/validate_facts.py
python scripts/check_coverage.py
python scripts/smoke_test.py
pytest -q
python eval/run_eval.py
```

## 当前结果

- 单测：24 passed
- 自测集：76/76 passed（原型用例）
- 朴素关键词基线：52/60（86.7%，仅 verdict 题）
- 覆盖：资格正/反例、缺条件、规则讲解、办理指引、特殊情形、风险对抗、越界、多轮

## 注意

- 当前是示例知识库，指标只验证流程和规则，不代表真实验收指标。
- 正式提交前应在 76 条基础上继续扩充并人工复核，加入人工复核和失败案例复盘。
- 高风险题（资格结论、金额、时限）必须人工复核。
