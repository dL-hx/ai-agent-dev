# =============================================================================
# Knowledge Agent API 镜像
# 启动方式：uvicorn app.main:app
# =============================================================================
FROM python:3.11-slim

WORKDIR /app

# 如果 requirements 里有需要编译的包，可取消注释
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     gcc build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码；vector_db/logs/.venv 等由 .dockerignore 排除
COPY . .

EXPOSE 8000

# 注意：如果 main.py 中 FastAPI 实例名不是 app，请改成对应变量名
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]