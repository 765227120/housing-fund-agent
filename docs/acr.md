# 阿里云 ACR 镜像迁移

Gitee 本身不提供容器镜像仓库。推荐把 GHCR 镜像复制到阿里云 ACR 个人版，国内评委可直接拉取。

## 1. 创建 ACR 个人版

1. 登录阿里云控制台，搜索“容器镜像服务 ACR”；
2. 开通 **个人版**（选择离评委近的地域，如华东1-杭州）；
3. 创建命名空间，例如 `boomteam`；
4. 创建仓库 `housing-fund-agent`，可见性选 **公开**；
5. 在“访问凭证”里设置 Registry 密码，记下 Registry 地址、用户名。

Registry 地址通常形如：

```text
registry.cn-hangzhou.aliyuncs.com
```

镜像地址：

```text
registry.cn-hangzhou.aliyuncs.com/<namespace>/housing-fund-agent:latest
```

## 2. 配置 GitHub Actions secrets

在仓库 Settings → Secrets and variables → Actions 添加：

| Secret | 内容 |
| --- | --- |
| `ACR_USERNAME` | ACR 访问凭证用户名 |
| `ACR_PASSWORD` | ACR Registry 密码 |

不要把这些值发到聊天里。

## 3. 触发迁移

仓库 Actions → `mirror-to-acr` → Run workflow：

- `acr_registry`：例如 `registry.cn-hangzhou.aliyuncs.com`
- `acr_namespace`：例如 `boomteam`
- `source_image`：默认 `ghcr.io/765227120/housing-fund-agent:latest`

工作流用 `docker buildx imagetools create` 复制多架构镜像，不重新构建。

## 4. 验证

```bash
docker pull registry.cn-hangzhou.aliyuncs.com/<namespace>/housing-fund-agent:latest
docker run --rm -p 8000:8000 registry.cn-hangzhou.aliyuncs.com/<namespace>/housing-fund-agent:latest
curl http://127.0.0.1:8000/readyz
```

公开仓库不需要登录即可拉取。

## 5. 提交字段

```text
制品仓库：registry.cn-hangzhou.aliyuncs.com/<namespace>/housing-fund-agent:latest
```

如果评委仍然要求登录，检查仓库可见性是否设置为“公开”。
