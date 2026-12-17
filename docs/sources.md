# 知识来源说明（原型）

当前仓库包含**示例数据和官方门户入口**，用于验证规则、引用和评测流程。条款级法律核验仍需人工完成，文中不把这些数据表述为已经完成法律审查的正式口径。

## 官方门户（已登记，待条款核验）

| 城市/层级 | 官方入口 | 状态 |
| --- | --- | --- |
| 国家 | 司法部国家行政法规库：https://xzfg.moj.gov.cn/front/law/detail?LawID=1222 | 门户已登记；2026 年第三次修订，条文序号以现行官方文本为准 |
| 北京 | https://gjj.beijing.gov.cn/web/zwfw5/386727/386730/386732/676591/index.html | 2026-12-17 已按官方操作指南核验 |
| 上海 | https://zwdt.sh.gov.cn/govPortals/bsfw/item/8834834d-d877-43e6-bedd-af0d06840fe2 | 2026-12-17 已按一网通办办事指南核验 |
| 广州 | https://www.gz.gov.cn/zwfw/zxfw/zffw/content/post_8776757.html | 2026-12-17 已按官方指南核验 |
| 深圳 | https://zjj.sz.gov.cn/ztfw/zfgjj/gjjbszn/tqlqz/ | 2026-12-17 已按官方指南核验 |
| 成都 | https://cdzfgjj.chengdu.gov.cn/cdgjj/c1156361/2026-09/20/content_e41f22f944dc4d9fb8db96ad6de11dad.shtml | 2026-12-17 已按官方细则核验 |
| 杭州 | https://gjj.hangzhou.gov.cn/ | 门户已登记，条款待核验 |
| 南京 | https://gjj.nanjing.gov.cn/bszn/tql/201905/t20190517_2235002.html | 2026-12-17 已按官方指南核验 |
| 武汉 | https://gjj.wuhan.gov.cn/hdjl/zcwd/zwzx_content_2024.html?metadataid=60815 | 门户已登记，条款待核验 |
| 苏州 | https://gjj.suzhou.gov.cn/szgjj/shtq/201911/3f83926ef30c4c6799b496933c99098b.shtml | 2026-12-17 已按官方指南核验 |
| 天津 | https://www.zfgjj.cn/tjgjjcms/mainSitePc/newsdetail.jsp?id=354785 | 2026-12-17 已按官方问答核验 |

## 已做的自动检查

```bash
python scripts/verify_sources.py --check-urls
```

- 检查 `data/sources.csv` 的 URL 格式、HTTP 可达性和 `verification_status`；
- 结果写入 `data/review/source_report.json`；
- 403/412/000 等状态表示站点反爬或网络不可达，不等于页面不存在，需要人工打开确认。

## 正式提交前必须做

1. 从国家法律法规数据库（flk.npc.gov.cn）、司法部国家行政法规库、中国政府网、住建部和缴存城市公积金中心官网获取原文。
2. 在 `data/sources.csv` 登记发布机构、URL、获取时间、文号/版本、生效日期、sha256。
3. 逐条核对 `clauses.jsonl` 和 `facts.jsonl`，把 `status` 从 `sample` 改为 `verified`，填写 `verified_by/verified_at`。
4. 运行 `python scripts/validate_facts.py`、`python scripts/check_coverage.py`、`pytest` 和 `eval/run_eval.py`。
5. 用人工复核流程审核高风险题：

```bash
python scripts/verify_sources.py --check-urls
python scripts/build_review_queue.py
# 人工填写 data/review/review_queue.csv 的 reviewer/review_status/notes
python scripts/apply_review.py
```

## 合规底线

- 只使用公开、无需登录、无需付费、来源明确的政策文本；
- 不采集身份证号、账号、余额、手机号等个人信息；
- 引用保留文件名称、发布机构、条款号和生效日期；
- 示例数据只用于原型验证，不构成政策依据。
