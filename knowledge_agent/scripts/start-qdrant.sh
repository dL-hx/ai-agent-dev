#!/usr/bin/env bash
# =============================================================================
# 本地启动 Qdrant（Git Bash / MSYS2）
# 存储目录固定指向 knowledge_agent/vector_db
# 用法：
#   bash scripts/start-qdrant-local.sh
# =============================================================================

set -euo pipefail

# Qdrant 可执行文件所在目录（Git Bash 路径格式）
QDRANT_DIR="/e/develop/qdrant"

# 向量库目录：先用 Git Bash 路径创建，再以 Windows 正斜杠路径传给 qdrant.exe
VECTOR_DB_BASH="/c/Users/Lenovo/Desktop/ai-agent-dev/knowledge_agent/vector_db"
VECTOR_DB_WIN="C:/Users/Lenovo/Desktop/ai-agent-dev/knowledge_agent/vector_db"

# 确保目录存在
mkdir -p "$VECTOR_DB_BASH"

# 配置 Qdrant 存储路径
export QDRANT__STORAGE__STORAGE_PATH="$VECTOR_DB_WIN"

echo "[Qdrant] 二进制目录: $QDRANT_DIR"
echo "[Qdrant] 存储目录  : $VECTOR_DB_WIN"
echo "[Qdrant] Dashboard : http://localhost:6333/dashboard"
echo "[Qdrant] 按 Ctrl+C 停止"
echo

cd "$QDRANT_DIR"
exec ./qdrant.exe