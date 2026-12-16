# 提交说明（三个成果）

## 1. 代码仓库

提交一个评审专家可访问的代码仓库地址（建议 public GitHub/Gitee）。

本目录已经是完整代码仓库：

```bash
cd housing-fund-agent
git init -b main
git add .
git commit -m "feat: housing fund policy consultation agent prototype"
```

在 GitHub/Gitee 新建空仓库后：

```bash
git remote add origin <你的仓库地址>
git push -u origin main
```

提交字段示例：

```text
https://github.com/<owner>/housing-fund-agent
```

如果仓库设为 private，请提前邀请评审账号，或在提交前改为 public。仓库中已排除 `.venv`、会话库和缓存；没有 API Key、个人信息或密钥。

## 2. 制品仓库（容器镜像）

仓库已带 `.github/workflows/docker.yml`：推送到 `main` 后，GitHub Actions 会自动构建
`linux/amd64` / `linux/arm64` 镜像并推到 GHCR。

镜像地址：

```text
ghcr.io/<github-owner>/housing-fund-agent:latest
```

操作步骤：

1. 把代码推到 GitHub 的 `main` 分支。
2. 打开仓库 **Actions**，确认 `build-and-push` 成功。
3. 打开仓库 **Packages**（或个人主页 Packages），把 `housing-fund-agent` 包可见性改为 public。
4. 用下面命令验证：

```bash
docker pull ghcr.io/<github-owner>/housing-fund-agent:latest
docker run --rm -p 8000:8000 ghcr.io/<github-owner>/housing-fund-agent:latest
curl http://127.0.0.1:8000/readyz
```

如果不想用 GHCR，也可以推 Docker Hub 或阿里云 ACR：

```bash
docker build -t <registry>/<namespace>/housing-fund-agent:latest .
docker push <registry>/<namespace>/housing-fund-agent:latest
```

制品字段填写镜像地址，例如：

```text
ghcr.io/<github-owner>/housing-fund-agent:latest
```

## 3. 技术文档

上传：

```text
/Users/boom/Desktop/国数竞赛/离退休公积金提取政策咨询智能体_boomTeam_参赛方案_终版.docx
```

文件约 185KB，低于 50MB，格式为 DOCX。内容已同步当前实现：6 城市示例数据、22 张事实卡、10 条规则、76 条自测集、21 项单测、SSE 和幂等缓存。如果平台更偏好 PDF，用 Word/WPS 打开后“另存为 PDF”再上传即可。

## 提交前检查

- [ ] 代码仓库 public，或评审账号已加入
- [ ] `README.md`、`Dockerfile`、`docs/`、`eval/report.md` 已提交
- [ ] GitHub Actions 构建成功，GHCR 包可见性为 public
- [ ] `ghcr.io/...` 镜像可 pull、容器可启动、`/readyz` 返回 ok
- [ ] 技术文档 DOCX 上传成功
- [ ] 文档和代码中示例数据均标注“待核验”，没有把示例口径写成正式政策
- [ ] 仓库没有 `.env`、API Key、个人身份证/手机号/账号等敏感信息

## 备注

当前 `data/` 为示例知识库，用于验证流程、规则和评测；正式评审前如能替换为官方核验数据，优先替换后再提交。若时间不够，保留文档和 README 中的“示例数据”声明，避免评审误读。
