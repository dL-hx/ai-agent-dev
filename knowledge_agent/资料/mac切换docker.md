# Knowledge Agent 启动与部署疑问总结
> 将来mac切换docker环境之后，服务与，qdrant启动。以及将来的docker学习部分，对主项目myTrader的docker化改造

## 1. Docker 还没修好，现在怎么跑？

- 当前 Windows 识别不到 `docker` 命令。
- 临时方案：
  - 用本地 `E:\develop\qdrant\qdrant.exe` 启动 Qdrant。
  - 另开终端用 `uvicorn` 启动 API。

## 2. Dockerfile 和 docker-compose.yml 放混了

- 截图里 `knowledge_agent/Dockerfile` 写的其实是 `docker-compose.yml` 的 `services:` 内容。
- 需要拆开：
  - `Dockerfile`：只负责构建 Python API 镜像，启动 `uvicorn app.main:app`。
  - `docker-compose.yml`：负责编排 `qdrant` + `api` 两个服务。

## 3. Qdrant 程序和数据分别放哪？

- Qdrant 程序：`E:\develop\qdrant\qdrant.exe`（建议放项目外）。
- 向量数据：项目里的 `knowledge_agent\vector_db`（磁盘持久化目录）。
- 本地启动时通过环境变量 `QDRANT__STORAGE__STORAGE_PATH` 指向 `vector_db`。

## 4. API 本地怎么启动？

- 在虚拟环境 `.venv` 中执行：

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload