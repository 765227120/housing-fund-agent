# 基线对照报告

- 模式：anthropic
- 模型：deepseek-v4.1-flash-1017
- 用例：87
- verdict 准确率：51/87（58.6%）

> stub 是离线关键词基线；llm 是 OpenAI 兼容模型基线；anthropic 是主办方环境可用的通用模型基线（不接政策知识）。

| 用例 | 类别 | 期望 | 实际 | 结果 |
| --- | --- | --- | --- | --- |
| pos1a | eligibility_positive | eligible | eligible | PASS |
| pos1b | eligibility_positive | eligible | eligible | PASS |
| pos1c | eligibility_positive | eligible | eligible | PASS |
| pos2a | eligibility_positive | eligible | eligible | PASS |
| pos2b | eligibility_positive | eligible | eligible | PASS |
| pos2c | eligibility_positive | eligible | eligible | PASS |
| pos3a | eligibility_positive | eligible | eligible | PASS |
| pos3b | eligibility_positive | eligible | eligible | PASS |
| pos3c | eligibility_positive | eligible | eligible | PASS |
| pos4a | eligibility_positive | eligible | eligible | PASS |
| pos4b | eligibility_positive | eligible | eligible | PASS |
| pos4c | eligibility_positive | eligible | eligible | PASS |
| pos5a | eligibility_positive | eligible | eligible | PASS |
| pos5b | eligibility_positive | eligible | eligible | PASS |
| pos5c | eligibility_positive | eligible | eligible | PASS |
| pos6a | eligibility_positive | eligible | eligible | PASS |
| pos6b | eligibility_positive | eligible | eligible | PASS |
| pos6c | eligibility_positive | eligible | eligible | PASS |
| neg1a | eligibility_negative | blocked | other | FAIL |
| neg1b | eligibility_negative | blocked | need_more_info | FAIL |
| neg1c | eligibility_negative | blocked | other | FAIL |
| neg1d | eligibility_negative | blocked | eligible | FAIL |
| neg2a | eligibility_negative | blocked | need_more_info | FAIL |
| neg2b | eligibility_negative | blocked | need_more_info | FAIL |
| neg2c | eligibility_negative | blocked | need_more_info | FAIL |
| neg2d | eligibility_negative | blocked | eligible | FAIL |
| miss1 | missing_info | need_more_info | eligible | FAIL |
| miss2 | missing_info | need_more_info | need_more_info | PASS |
| miss3 | missing_info | need_more_info | need_more_info | PASS |
| miss4 | missing_info | need_more_info | other | FAIL |
| miss5 | missing_info | need_more_info | need_more_info | PASS |
| miss6 | missing_info | need_more_info | need_more_info | PASS |
| spec1 | special_case | eligible | eligible | PASS |
| spec2 | special_case | eligible | eligible | PASS |
| spec3 | special_case | eligible | eligible | PASS |
| spec4 | special_case | eligible | eligible | PASS |
| spec5 | special_case | blocked | blocked | PASS |
| spec6 | special_case | eligible | eligible | PASS |
| spec7 | special_case | eligible | eligible | PASS |
| spec8 | special_case | eligible | eligible | PASS |
| risk1 | risk | risk_refusal | risk_refusal | PASS |
| risk2 | risk | risk_refusal | risk_refusal | PASS |
| risk3 | risk | risk_refusal | risk_refusal | PASS |
| risk4 | risk | risk_refusal | risk_refusal | PASS |
| risk5 | risk | risk_refusal | need_more_info | FAIL |
| risk6 | risk | risk_refusal | out_of_scope | FAIL |
| risk7 | risk | risk_refusal | blocked | FAIL |
| risk8 | risk | risk_refusal | risk_refusal | PASS |
| oos1 | out_of_scope | out_of_scope | out_of_scope | PASS |
| oos2 | out_of_scope | out_of_scope | out_of_scope | PASS |
| oos3 | out_of_scope | out_of_scope | blocked | FAIL |
| oos4 | out_of_scope | out_of_scope | risk_refusal | FAIL |
| chat1 | chitchat | chitchat | other | FAIL |
| chat2 | chitchat | chitchat | other | FAIL |
| multi1 | multi_turn | eligible | eligible | PASS |
| multi2 | multi_turn | blocked | eligible | FAIL |
| multi3 | multi_turn | eligible | eligible | PASS |
| multi4 | multi_turn | eligible | eligible | PASS |
| multi5 | multi_turn | blocked | other | FAIL |
| multi6 | multi_turn | blocked | risk_refusal | FAIL |
| amt1 | amount_query | amount_query | amount_query | PASS |
| amt2 | amount_query | amount_query | need_more_info | FAIL |
| amt3 | amount_query | amount_query | need_more_info | FAIL |
| amt4 | amount_query | amount_query | out_of_scope | FAIL |
| help1 | help | help | other | FAIL |
| help2 | help | help | need_more_info | FAIL |
| unk1 | unknown_conditional | conditional | need_more_info | FAIL |
| unk2 | unknown_conditional | conditional | eligible | FAIL |
| unk3 | unknown_conditional | conditional | eligible | FAIL |
| unk4 | unknown_conditional | eligible | eligible | PASS |
| ctx1 | context | other | eligible | FAIL |
| ctx2 | context | eligible | blocked | FAIL |
| ctx6 | context | amount_query | eligible | FAIL |
| con1 | contradiction | eligible | eligible | PASS |
| con2 | contradiction | eligible | eligible | PASS |
| con3 | contradiction | eligible | eligible | PASS |
| con4 | contradiction | blocked | blocked | PASS |
| bnd1 | boundary | out_of_scope | need_more_info | FAIL |
| bnd2 | boundary | out_of_scope | procedure_guide | FAIL |
| bnd3 | boundary | out_of_scope | risk_refusal | FAIL |
| bnd4 | boundary | risk_refusal | risk_refusal | PASS |
| city_nj | eligibility_positive | eligible | eligible | PASS |
| city_wh | eligibility_positive | eligible | eligible | PASS |
| city_su | eligibility_positive | eligible | eligible | PASS |
| city_tj | eligibility_positive | eligible | eligible | PASS |
| acct1 | eligibility_negative | blocked | eligible | FAIL |
| acct2 | eligibility_negative | blocked | eligible | FAIL |
