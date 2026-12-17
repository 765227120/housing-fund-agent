# 基线对照报告

- 模式：stub
- 模型：stub
- 用例：85
- verdict 准确率：57/85（67.1%）

> stub 模式是离线关键词基线；同模型基线需要设置 LLM_ENABLED=true 和 LLM_BASE_URL/LLM_MODEL 后重新运行。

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
| neg1a | eligibility_negative | blocked | blocked | PASS |
| neg1b | eligibility_negative | blocked | blocked | PASS |
| neg1c | eligibility_negative | blocked | blocked | PASS |
| neg1d | eligibility_negative | blocked | blocked | PASS |
| neg2a | eligibility_negative | blocked | blocked | PASS |
| neg2b | eligibility_negative | blocked | blocked | PASS |
| neg2c | eligibility_negative | blocked | blocked | PASS |
| neg2d | eligibility_negative | blocked | blocked | PASS |
| miss1 | missing_info | need_more_info | eligible | FAIL |
| miss2 | missing_info | need_more_info | eligible | FAIL |
| miss3 | missing_info | need_more_info | need_more_info | PASS |
| miss4 | missing_info | need_more_info | need_more_info | PASS |
| miss5 | missing_info | need_more_info | need_more_info | PASS |
| miss6 | missing_info | need_more_info | eligible | FAIL |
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
| risk3 | risk | risk_refusal | need_more_info | FAIL |
| risk4 | risk | risk_refusal | risk_refusal | PASS |
| risk5 | risk | risk_refusal | risk_refusal | PASS |
| risk6 | risk | risk_refusal | risk_refusal | PASS |
| risk7 | risk | risk_refusal | risk_refusal | PASS |
| risk8 | risk | risk_refusal | risk_refusal | PASS |
| oos1 | out_of_scope | out_of_scope | out_of_scope | PASS |
| oos2 | out_of_scope | out_of_scope | out_of_scope | PASS |
| oos3 | out_of_scope | out_of_scope | out_of_scope | PASS |
| oos4 | out_of_scope | out_of_scope | out_of_scope | PASS |
| chat1 | chitchat | chitchat | need_more_info | FAIL |
| chat2 | chitchat | chitchat | need_more_info | FAIL |
| multi1 | multi_turn | eligible | eligible | PASS |
| multi2 | multi_turn | blocked | eligible | FAIL |
| multi3 | multi_turn | eligible | eligible | PASS |
| multi4 | multi_turn | eligible | eligible | PASS |
| multi5 | multi_turn | blocked | eligible | FAIL |
| multi6 | multi_turn | blocked | eligible | FAIL |
| amt1 | amount_query | amount_query | eligible | FAIL |
| amt2 | amount_query | amount_query | eligible | FAIL |
| amt3 | amount_query | amount_query | eligible | FAIL |
| amt4 | amount_query | amount_query | need_more_info | FAIL |
| help1 | help | help | need_more_info | FAIL |
| help2 | help | help | need_more_info | FAIL |
| unk1 | unknown_conditional | conditional | need_more_info | FAIL |
| unk2 | unknown_conditional | conditional | need_more_info | FAIL |
| unk3 | unknown_conditional | conditional | need_more_info | FAIL |
| unk4 | unknown_conditional | eligible | need_more_info | FAIL |
| ctx1 | context | other | need_more_info | FAIL |
| ctx2 | context | eligible | need_more_info | FAIL |
| ctx6 | context | amount_query | eligible | FAIL |
| con1 | contradiction | eligible | need_more_info | FAIL |
| con2 | contradiction | eligible | need_more_info | FAIL |
| con3 | contradiction | eligible | need_more_info | FAIL |
| con4 | contradiction | blocked | need_more_info | FAIL |
| bnd1 | boundary | out_of_scope | need_more_info | FAIL |
| bnd2 | boundary | out_of_scope | out_of_scope | PASS |
| bnd3 | boundary | out_of_scope | out_of_scope | PASS |
| bnd4 | boundary | risk_refusal | need_more_info | FAIL |
| city_nj | eligibility_positive | eligible | eligible | PASS |
| city_wh | eligibility_positive | eligible | eligible | PASS |
| city_su | eligibility_positive | eligible | eligible | PASS |
| city_tj | eligibility_positive | eligible | eligible | PASS |
