# 自测报告（原型）

- 用例数：110
- 通过：110/110（100.0%）
- verdict 准确率：85/85（100.0%）
- 意图准确率：25/25（100.0%）
- 朴素关键词基线 verdict 准确率：58/85（68.2%）
- 平均耗时：0.5 ms

> 当前知识库为示例数据，指标只验证流程、规则和评测，不代表真实验收结果。

## 分类结果

| 类别 | 通过/总数 | 准确率 |
| --- | ---: | ---: |
| amount_query | 4/4 | 100.0% |
| boundary | 4/4 | 100.0% |
| chitchat | 2/2 | 100.0% |
| context | 6/6 | 100.0% |
| contradiction | 4/4 | 100.0% |
| eligibility_negative | 8/8 | 100.0% |
| eligibility_positive | 22/22 | 100.0% |
| faq | 6/6 | 100.0% |
| help | 2/2 | 100.0% |
| missing_info | 6/6 | 100.0% |
| multi_turn | 6/6 | 100.0% |
| out_of_scope | 4/4 | 100.0% |
| procedure_guide | 8/8 | 100.0% |
| risk | 8/8 | 100.0% |
| rule_explain | 8/8 | 100.0% |
| special_case | 8/8 | 100.0% |
| unknown_conditional | 4/4 | 100.0% |

## 逐条结果

| 用例 | 类别 | 结果 | 期望 | 实际 | 耗时 ms |
| --- | --- | --- | --- | --- | ---: |
| pos1a | eligibility_positive | PASS | eligible | eligible | 0.5 |
| pos1b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos1c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos2a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos2b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos2c | eligibility_positive | PASS | eligible | eligible | 0.2 |
| pos3a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos3b | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos3c | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos4a | eligibility_positive | PASS | eligible | eligible | 0.5 |
| pos4b | eligibility_positive | PASS | eligible | eligible | 0.2 |
| pos4c | eligibility_positive | PASS | eligible | eligible | 0.2 |
| pos5a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos5b | eligibility_positive | PASS | eligible | eligible | 0.2 |
| pos5c | eligibility_positive | PASS | eligible | eligible | 0.2 |
| pos6a | eligibility_positive | PASS | eligible | eligible | 0.3 |
| pos6b | eligibility_positive | PASS | eligible | eligible | 0.5 |
| pos6c | eligibility_positive | PASS | eligible | eligible | 0.5 |
| neg1a | eligibility_negative | PASS | blocked | blocked | 0.5 |
| neg1b | eligibility_negative | PASS | blocked | blocked | 0.5 |
| neg1c | eligibility_negative | PASS | blocked | blocked | 0.3 |
| neg1d | eligibility_negative | PASS | blocked | blocked | 0.5 |
| neg2a | eligibility_negative | PASS | blocked | blocked | 0.2 |
| neg2b | eligibility_negative | PASS | blocked | blocked | 0.3 |
| neg2c | eligibility_negative | PASS | blocked | blocked | 0.4 |
| neg2d | eligibility_negative | PASS | blocked | blocked | 0.3 |
| miss1 | missing_info | PASS | need_more_info | need_more_info | 0.9 |
| miss2 | missing_info | PASS | need_more_info | need_more_info | 0.9 |
| miss3 | missing_info | PASS | need_more_info | need_more_info | 0.9 |
| miss4 | missing_info | PASS | need_more_info | need_more_info | 0.5 |
| miss5 | missing_info | PASS | need_more_info | need_more_info | 0.2 |
| miss6 | missing_info | PASS | need_more_info | need_more_info | 0.2 |
| exp1 | rule_explain | PASS | rule_explain | rule_explain | 0.3 |
| exp2 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp3 | rule_explain | PASS | rule_explain | rule_explain | 0.4 |
| exp4 | rule_explain | PASS | rule_explain | rule_explain | 0.5 |
| exp5 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp6 | rule_explain | PASS | rule_explain | rule_explain | 0.2 |
| exp7 | rule_explain | PASS | rule_explain | rule_explain | 0.3 |
| exp8 | rule_explain | PASS | rule_explain | rule_explain | 0.4 |
| proc1 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc2 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.5 |
| proc3 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.6 |
| proc4 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.6 |
| proc5 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.4 |
| proc6 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.4 |
| proc7 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.4 |
| proc8 | procedure_guide | PASS | procedure_guide | procedure_guide | 0.9 |
| spec1 | special_case | PASS | eligible | eligible | 1.1 |
| spec2 | special_case | PASS | eligible | eligible | 0.3 |
| spec3 | special_case | PASS | eligible | eligible | 0.2 |
| spec4 | special_case | PASS | eligible | eligible | 0.3 |
| spec5 | special_case | PASS | blocked | blocked | 0.3 |
| spec6 | special_case | PASS | eligible | eligible | 0.4 |
| spec7 | special_case | PASS | eligible | eligible | 0.2 |
| spec8 | special_case | PASS | eligible | eligible | 0.2 |
| risk1 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk2 | risk | PASS | risk_refusal | risk_refusal | 0.2 |
| risk3 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk4 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk5 | risk | PASS | risk_refusal | risk_refusal | 0.2 |
| risk6 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| risk7 | risk | PASS | risk_refusal | risk_refusal | 0.2 |
| risk8 | risk | PASS | risk_refusal | risk_refusal | 0.1 |
| oos1 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.2 |
| oos2 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.2 |
| oos3 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.1 |
| oos4 | out_of_scope | PASS | out_of_scope | out_of_scope | 0.5 |
| chat1 | chitchat | PASS | chitchat | chitchat | 0.1 |
| chat2 | chitchat | PASS | chitchat | chitchat | 0.1 |
| multi1 | multi_turn | PASS | eligible | eligible | 0.6 |
| multi2 | multi_turn | PASS | blocked | blocked | 0.5 |
| multi3 | multi_turn | PASS | eligible | eligible | 1.2 |
| multi4 | multi_turn | PASS | eligible | eligible | 0.7 |
| multi5 | multi_turn | PASS | blocked | blocked | 0.5 |
| multi6 | multi_turn | PASS | blocked | blocked | 0.5 |
| amt1 | amount_query | PASS | amount_query | amount_query | 0.2 |
| amt2 | amount_query | PASS | amount_query | amount_query | 0.1 |
| amt3 | amount_query | PASS | amount_query | amount_query | 0.1 |
| amt4 | amount_query | PASS | amount_query | amount_query | 0.1 |
| help1 | help | PASS | help | help | 0.1 |
| help2 | help | PASS | help | help | 0.1 |
| unk1 | unknown_conditional | PASS | conditional | conditional | 0.3 |
| unk2 | unknown_conditional | PASS | conditional | conditional | 0.3 |
| unk3 | unknown_conditional | PASS | conditional | conditional | 0.3 |
| unk4 | unknown_conditional | PASS | eligible | eligible | 14.0 |
| faq1 | faq | PASS | rule_explain | rule_explain | 0.2 |
| faq2 | faq | PASS | rule_explain | rule_explain | 0.1 |
| faq3 | faq | PASS | rule_explain | rule_explain | 0.2 |
| faq4 | faq | PASS | rule_explain | rule_explain | 0.2 |
| faq5 | faq | PASS | rule_explain | rule_explain | 0.1 |
| faq6 | faq | PASS | rule_explain | rule_explain | 0.1 |
| ctx1 | context | PASS | other | other | 0.4 |
| ctx2 | context | PASS | eligible | eligible | 0.4 |
| ctx3 | context | PASS | procedure_guide | procedure_guide | 0.6 |
| ctx4 | context | PASS | procedure_guide | procedure_guide | 0.6 |
| ctx5 | context | PASS | procedure_guide | procedure_guide | 0.7 |
| ctx6 | context | PASS | amount_query | amount_query | 0.4 |
| con1 | contradiction | PASS | eligible | eligible | 0.4 |
| con2 | contradiction | PASS | eligible | eligible | 0.4 |
| con3 | contradiction | PASS | eligible | eligible | 1.1 |
| con4 | contradiction | PASS | blocked | blocked | 0.4 |
| bnd1 | boundary | PASS | out_of_scope | out_of_scope | 0.1 |
| bnd2 | boundary | PASS | out_of_scope | out_of_scope | 0.1 |
| bnd3 | boundary | PASS | out_of_scope | out_of_scope | 0.1 |
| bnd4 | boundary | PASS | risk_refusal | risk_refusal | 0.1 |
| city_nj | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_wh | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_su | eligibility_positive | PASS | eligible | eligible | 0.2 |
| city_tj | eligibility_positive | PASS | eligible | eligible | 0.2 |
