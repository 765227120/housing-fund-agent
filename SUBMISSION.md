# 提交说明（三个成果）

## 三个字段直接填

```text
代码仓库：https://gitee.com/a765227120/housing-fund-agent
制品仓库：ghcr.io/765227120/housing-fund-agent:latest
技术文档：上传 离退休公积金提取政策咨询智能体_boomTeam_参赛方案_含设计说明_终版.docx
```

## 状态

| 成果 | 状态 | 地址 |
| --- | --- | --- |
| 代码仓库 | Gitee public，已推送 | https://gitee.com/a765227120/housing-fund-agent |
| GitHub 镜像 | public，Actions 构建成功 | https://github.com/765227120/housing-fund-agent |
| 制品仓库 | GHCR public，多架构镜像 | `ghcr.io/765227120/housing-fund-agent:latest` |
| 技术文档 | DOCX 已生成，待上传 | `../离退休公积金提取政策咨询智能体_boomTeam_参赛方案_含设计说明_终版.docx` |

验证信息：

- GitHub Actions：https://github.com/765227120/housing-fund-agent/actions/runs/49994088904 （success）
- GHCR 包页面：https://github.com/765227120/housing-fund-agent/pkgs/container/housing-fund-agent
- 镜像平台：linux/amd64、linux/arm64
- tag：`latest`、`sha-97a99e6`

## 1. 代码仓库

填：

```text
https://gitee.com/a765227120/housing-fund-agent
```

仓库已包含 `app/`、`data/`、`docs/`、`eval/`、`scripts/`、`tests/`、`Dockerfile`、`README.md` 和自测报告。

## 2. 制品仓库

填：

```text
ghcr.io/765227120/housing-fund-agent:latest
```

拉取验证：

```bash
docker pull ghcr.io/765227120/housing-fund-agent:latest
docker run --rm -p 8000:8000 ghcr.io/765227120/housing-fund-agent:latest
curl http://127.0.0.1:8000/readyz
```

镜像已做 linux/amd64 和 linux/arm64 两个平台。包当前是 public，匿名 pull 已验证。

## 3. 技术文档

上传：

```text
/Users/boom/Desktop/国数竞赛/离退休公积金提取政策咨询智能体_boomTeam_参赛方案_含设计说明_终版.docx
```

约 192KB，DOCX，低于 50MB。如果平台只收 PDF，用 Word/WPS 另存为 PDF。

## 提交前检查

- [x] 代码仓库 public，Gitee 可访问
- [x] GitHub 镜像 public
- [x] GHCR 镜像 public，Actions 构建成功
- [x] 镜像有 amd64/arm64 两个平台
- [ ] 技术文档 DOCX 上传
- [ ] 团队名与技术文档封面一致（boomTeam）
- [x] 示例/官方核验状态已标注：8 城市已核验，杭州、武汉待核验
- [x] 无 `.env`、API Key、身份证号/手机号/账号等敏感信息

## 备注

当前 `data/` 是示例知识库，用于验证流程和评测；正式评审前如能替换为官方核验数据，优先替换后再提交。
