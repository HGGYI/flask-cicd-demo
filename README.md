# Flask Dockerized CI/CD Demo

基于 Python Flask + Gunicorn + Docker 多阶段构建的容器化示例应用，配套完整的 GitHub Actions CI/CD 流水线（单元测试 → 构建镜像 → 推送 Docker Hub → 服务器自动化部署与健康检查）。

## 接口说明

- `GET /`：返回服务欢迎信息、版本号（`APP_VERSION`）、部署轨道（`DEPLOY_TRACK`）、环境与容器主机名。
- `GET /health`：健康检查探针接口，返回 `200 OK` 与 `{"status": "healthy"}`。
- `GET /api/info`：返回服务元信息与 Python 版本。
- `POST /api/calculate`：四则运算接口，支持 `{"a": 10, "b": 5, "op": "add"|"sub"|"mul"|"div"}`，对非法类型、不支持运算符与除零返回 `400`。

## 本地运行与测试

```bash
pip install -r requirements-dev.txt
pytest -v
docker build -t flask-cicd-demo:local .
docker run --rm -p 5000:5000 flask-cicd-demo:local
```

## GitHub Secrets 配置

在仓库 `Settings -> Secrets and variables -> Actions` 中配置：
- `DOCKERHUB_USERNAME`（必需）：Docker Hub 用户名
- `DOCKERHUB_TOKEN`（必需）：Docker Hub Personal Access Token
- `SERVER_HOST`（可选，有云服务器时配置）：目标服务器公网 IP 或域名
- `SERVER_USER`（可选）：SSH 登录用户名（如 `root` 或 `ubuntu`）
- `SERVER_SSH_KEY`（可选）：SSH 私钥全文
- `SERVER_PORT`（可选）：SSH 端口，默认 `22`
