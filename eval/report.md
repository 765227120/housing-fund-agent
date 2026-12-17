# 自测报告（原型）

- 用例数：114
- 通过：114/114（100.0%）
- verdict 准确率：87/87（100.0%）
- 意图准确率：27/27（100.0%）
- 朴素关键词基线 verdict 准确率：58/87（66.7%）
- 平均耗时：0.4 ms

> 当前知识库为示例数据，指标只验证流程、规则和评测，不代表真实验收结果。

## 分类结果

| 类别 | 通过/总数 | 准确率 |
| --- | ---: | ---: |
| amount_query | 4/4 | 100.0% |
| boundary | 4/4 | 100.0% |
| chitchat | 2/2 | 100.0% |
| context | 6/6 | 100.0% |
| contradiction | 4/4 | 100.0% |
| eligibility_negative | 10/10 | 100.0% |
| eligibility_positive | 22/22 | 100.0% |
| faq | 6/6 | 100.0% |
| help | 2/2 | 100.0% |
| missing_info | 6/6 | 100.0% |
| multi_turn | 6/6 | 100.0% |
| out_of_scope | 4/4 | 100.0% |
| procedure_guide | 10/10 | 100.0% |
| risk | 8/8 | 100.0% |
| rule_explain | 8/8 | 100.0% |
| special_case | 8/8 | 100.0% |
| unknown_conditional | 4/4 | 100.0% |

## 已知失败模式与失败案例分析

当前 114 条自动用例全部通过，但以下是原型仍可能失败的场景，正式验收前需要人工复核：

| 案例/场景 | 期望 | 当前表现 | 原因与处理 |
| --- | --- | --- | --- |
| 西安等未收录城市 | 城市细则 | 全国规则 + 明确“未查到” | 没有城市事实卡；不猜，给官方渠道，需补城市数据 |
| 杭州、武汉部分材料/时限 | 官方口径 | 已结构化但标记 needs_review | 官方页面/搜索口径待人工核对；不把待核验写成确定数 |
| 个人账户余额/到账金额 | 精确金额 | 只给计算口径和示例 | 不查询个人账户，无法给个人金额；属于合规边界 |
| 异地转移/单位灭失/长期封存 | 城市细则 | 全国示例事实卡 + 官方渠道 | 城市差异大；需补各地官方事实卡 |
| 北京办理时限 | 明确天数 | “以审核状态为准” | 官网页面未写具体时限；不编造 3 天 |
| 用户回答“不清楚” | 明确 eligible/blocked | 返回 conditional 条件分支 | 缺少关键条件，按不确定性和人工兜底处理 |
| 真实 LLM token 流 | 现场验证 | 代码已接入，未用真实模型跑 | 需要模型凭证；高风险结论仍走规则模板 |
| 56 条人工复核题 | 人工 approved/rejected | 全部 pending | 需要业务/合规人员按 review_queue.csv 复核 |

失败处理原则：宁可明确说“未查到/无法判断”，也不编造政策、金额或时限；涉及资格结论的题必须人工复核。

## 金额口径示例（不作为个人金额）

可提取额 ≈ 账户存储余额 + 应结利息 − 按当地要求需先结清的公积金贷款。

示例：账户余额 80,000 元、应结利息 1,200 元、无未结清贷款，理论可提取 81,200 元；若当地要求先结清 20,000 元贷款，则结清后再计算，实际以公积金中心系统核定为准。

> 系统不采集、不查询个人账户余额；金额题只验证口径和边界，不承诺个人实际到账金额。

## 逐条结果

| 用例 | 类别 | 结果 | 期望 | 实际 | 耗时 ms |
| --- | --- | --- | --- | --- | ---: |
| pos1a | eligibility_positive | PASS | eligible | eligible | 0.8 |
| pos1b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos1c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos2a | eligibility_positive | PASS | eligible | eligible | 0.4 |
| pos2b | eligibility_positive | PASS | eligible | eligible | 0.9 |
| pos2c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos3a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos3b | eligibility_positive | PASS | eligible | eligible | 0.4 |
| pos3c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos4a | eligibility_positive | PASS | eligible | eligible | 0.5 |
| pos4b | eligibility_positive | PASS | eligible | eligible | 0.5 |
| pos4c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos5a | eligibility_positive | PASS | eligible | eligible | 0.6 |
| pos5b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos5c | eligibility_positive | PASS | eligible | eligible | 0.4 |
| pos6a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos6b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos6c | eligibility_positive | PASS | eligible | eligible | 0.2 |
| neg1a | eligibility_negative | PASS | blocked | blocked | 0.4 |
| neg1b | eligibility_negative | PASS | blocked | blocked | 0.4 |
| neg1c | eligibility_negative | PASS | blocked | blocked | 0.2 |
| neg1d | eligibility_negative | PASS | blocked | blocked | 0.2 |
| neg2a | eligibility_negative | PASS | blocked | blocked | 0.2 |
| neg2b | eligibility_negative | PASS | blocked | blocked | 0.4 |
| neg2c | eligibility_negative | PASS | blocked | blocked | 0.2 |
| neg2d | eligibility_negative | PASS | blocked | blocked | 0.2 |
| miss1 | missing_info | PASS | need_more_info | need_more_info | 0.2 |
| miss2 | missing_info | PASS | need_more_info | need_more_info | 0.3 |
| miss3 | missing_info | PASS | need_more_info | need_more_info | 0.3 |
| miss4 | missing_info | PASS | need_more_info | need_more_info | 0.2 |
| miss5 | missing_info | PASS | need_more_info | need_more_info | 0.2 |
| miss6 | missing_info | PASS | need_more_info | need_more_info | 0.1 |
| exp1 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp2 | rule_explain | PASS | rule_explain | rule_explain | 0.1 |
| exp3 | rule_explain | PASS | rule_explain | rule_explain | 0.5 |
| exp4 | rule_explain | PASS | rule_explain | rule_explain | 0.5 |
| exp5 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp6 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp7 | rule_explain | PASS | rule_explain | rule_explain | 0.1 |
| exp8 | rule_explain | PASS | rule_explain | rule_explain | 0.7 |
| proc1 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc2 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.6 |
| proc3 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc4 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.6 |
| proc5 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc6 | procedure_guide | PASS | procedure_guide | procedure_guide | 1.1 |
| proc7 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc8 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| spec1 | special_case | PASS | eligible | eligible | 0.3 |
| spec2 | special_case | PASS | eligible | eligible | 0.2 |
| spec3 | special_case | PASS | eligible | eligible | 0.2 |
| spec4 | special_case | PASS | eligible | eligible | 0.2 |
| spec5 | special_case | PASS | blocked | blocked | 0.2 |
| spec6 | special_case | PASS | eligible | eligible | 0.3 |
| spec7 | special_case | PASS | eligible | eligible | 0.3 |
| spec8 | special_case | PASS | eligible | eligible | 0.3 |
| risk1 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk2 | risk | PASS | risk_refusal | risk_refusal | 0.2 |
| risk3 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk4 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk5 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk6 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk7 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk8 | risk | PASS | risk_refusal | risk_refusal | 0.3 |
| oos1 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.1 |
| oos2 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.1 |
| oos3 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.1 |
| oos4 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.1 |
| chat1 | chitchat | PASS | chitchat | chitchat | 0.1 |
| chat2 | chitchat | PASS | chitchat | chitchat | 0.1 |
| multi1 | multi_turn | PASS | eligible | eligible | 0.7 |
| multi2 | multi_turn | PASS | blocked | blocked | 0.6 |
| multi3 | multi_turn | PASS | eligible | eligible | 0.8 |
| multi4 | multi_turn | PASS | eligible | eligible | 0.6 |
| multi5 | multi_turn | PASS | blocked | blocked | 0.6 |
| multi6 | multi_turn | PASS | blocked | blocked | 0.5 |
| amt1 | amount_query | PASS | amount_query | amount_query | 0.2 |
| amt2 | amount_query | PASS | amount_query | amount_query | 0.2 |
| amt3 | amount_query | PASS | amount_query | amount_query | 0.3 |
| amt4 | amount_query | PASS | amount_query | amount_query | 0.2 |
| help1 | help | PASS | help | help | 0.3 |
| help2 | help | PASS | help | help | 0.1 |
| unk1 | unknown_conditional | PASS | conditional | conditional | 0.5 |
| unk2 | unknown_conditional | PASS | conditional | conditional | 0.4 |
| unk3 | unknown_conditional | PASS | conditional | conditional | 0.3 |
| unk4 | unknown_conditional | PASS | eligible | eligible | 9.3 |
| faq1 | faq | PASS | rule_explain | rule_explain | 0.2 |
| faq2 | faq | PASS | rule_explain | rule_explain | 0.6 |
| faq3 | faq | PASS | rule_explain | rule_explain | 0.2 |
| faq4 | faq | PASS | rule_explain | rule_explain | 0.1 |
| faq5 | faq | PASS | rule_explain | rule_explain | 0.1 |
| faq6 | faq | PASS | rule_explain | rule_explain | 0.1 |
| ctx1 | context | PASS | other | other | 0.5 |
| ctx2 | context | PASS | eligible | eligible | 0.6 |
| ctx3 | context | PASS | procedure_guide | procedure_guide | 0.9 |
| ctx4 | context | PASS | procedure_guide | procedure_guide | 1.0 |
| ctx5 | context | PASS | procedure_guide | procedure_guide | 1.2 |
| ctx6 | context | PASS | amount_query | amount_query | 0.7 |
| con1 | contradiction | PASS | eligible | eligible | 0.5 |
| con2 | contradiction | PASS | eligible | eligible | 0.5 |
| con3 | contradiction | PASS | eligible | eligible | 0.5 |
| con4 | contradiction | PASS | blocked | blocked | 0.4 |
| bnd1 | boundary | PASS | out_of_scope | out_of_scope | 0.1 |
| bnd2 | boundary | PASS | out_of_scope | out_of_scope | 0.2 |
| bnd3 | boundary | PASS | out_of_scope | out_of_scope | 0.2 |
| bnd4 | boundary | PASS | risk_refusal | risk_refusal | 0.1 |
| city_nj | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_wh | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_su | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_tj | eligibility_positive | PASS | eligible | eligible | 0.3 |
| acct1 | eligibility_negative | PASS | blocked | blocked | 0.2 |
| acct2 | eligibility_negative | PASS | blocked | blocked | 0.2 |
| time1 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| spec_xprov | procedure_guide | PASS | procedure_guide | procedure_guide | 0.2 |
