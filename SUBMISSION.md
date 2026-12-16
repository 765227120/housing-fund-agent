# 提交说明（三个成果）

## 当前状态

| 成果 | 状态 | 地址/文件 |
| --- | --- | --- |
| 代码仓库 | 已推送到 Gitee，public | https://gitee.com/a765227120/housing-fund-agent |
| 制品仓库 | 待选 registry（Gitee 不跑 GitHub Actions） | 见下文方案 |
| 技术文档 | DOCX 已生成 | `../离退休公积金提取政策咨询智能体_boomTeam_参赛方案_终版.docx` |

代码仓库 tag：`v0.1.0`。

## 1. 代码仓库

提交字段直接填：

```text
https://gitee.com/a765227120/housing-fund-agent
```

仓库已包含：`app/`、`data/`、`docs/`、`eval/`、`scripts/`、`tests/`、`Dockerfile`、`README.md`、`eval/report.md`。

## 2. 制品仓库（需要选一个 registry）

Gitee 仓库不会触发仓库里的 GitHub Actions，所以 GHCR 工作流不可用。以下三种方案选一种：

### 方案 A：GitHub 镜像 + GHCR（最省事，需 GitHub 账号）

1. 在 GitHub 新建空仓库 `housing-fund-agent`。
2. 把本仓库推一份镜像到 GitHub（可只作为镜像仓库）。
3. GitHub Actions 会自动构建多架构镜像并推到：
   `ghcr.io/<github-owner>/housing-fund-agent:latest`
4. 把 GHCR 包可见性改为 public。
5. 制品字段填上面的镜像地址。

### 方案 B：Gitee Go + Docker Hub / 阿里云 ACR（全部在 Gitee 内）

需要你有一个 Docker Hub 或阿里云 ACR 账号，并在 Gitee Go 的凭证管理里配置 registry 用户名/密码。

Gitee Go 的 `build@docker` 步骤示例：

```yaml
version: '1.0'
name: housing-fund-agent
displayName: housing-fund-agent
steps:
  - step: build@docker
    name: build_docker
    displayName: 镜像构建
    repository: registry.cn-hangzhou.aliyuncs.com
    username: ${REGISTRY_USERNAME}
    password: ${REGISTRY_PASSWORD}
    tag: <namespace>/housing-fund-agent:latest
    dockerfile: ./Dockerfile
    isCache: false
```

具体流水线结构和凭证引用以 Gitee Go 控制台为准；配置好后把镜像地址填到制品字段。

### 方案 C：Gitee 发行版（保底，不是容器镜像）

如果暂时没有 registry，可以在 Gitee 仓库的“发行版”里基于 tag `v0.1.0` 创建 Release，上传 `housing-fund-agent.zip`。制品字段填 Release 页面地址，并在说明里写“容器镜像可由仓库 Dockerfile 构建”。

这条路线能保证评审可下载代码制品，但严格来说不是容器镜像仓库，优先级最低。

## 3. 技术文档

上传：

```text
/Users/boom/Desktop/国数竞赛/离退休公积金提取政策咨询智能体_boomTeam_参赛方案_终版.docx
```

约 185KB，DOCX，低于 50MB。如果平台只收 PDF，用 Word/WPS 另存为 PDF。

## 提交前检查

- [x] 代码仓库 public，Gitee 可访问
- [x] tag `v0.1.0` 已推送
- [ ] 制品 registry 已选定并上传
- [ ] 技术文档 DOCX 上传
- [ ] 团队名与技术文档封面一致（boomTeam）
- [ ] 示例数据声明保留
- [ ] 无 `.env`、API Key、身份证号/手机号/账号等敏感信息

## 备注

当前 `data/` 是示例知识库，用于验证流程和评测；正式评审前如能替换为官方核验数据，优先替换后再提交。
