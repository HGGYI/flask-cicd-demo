# =====================================================
# 阶段 1: 构建阶段 (builder)
# 目的：安装运行时依赖，避免构建缓存进入最终镜像
# =====================================================
FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# =====================================================
# 阶段 2: 运行阶段 (runtime)
# 目的：使用同系列精简基础镜像，以非 root 用户运行服务
# =====================================================
FROM python:3.12-slim AS runtime

ARG APP_VERSION=v1.0.0
ARG DEPLOY_TRACK=stable

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY app.py .

ENV APP_VERSION=${APP_VERSION} \
    DEPLOY_TRACK=${DEPLOY_TRACK} \
    DEPLOY_ENV=production \
    PYTHONUNBUFFERED=1

EXPOSE 5000

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)" || exit 1

USER appuser

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
