import os
# 指定国内镜像源（下载时用）
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from huggingface_hub import snapshot_download

print("开始下载模型到本地项目目录...")
# 将模型下载到当前项目下的 ./models/bge-small-zh-v1.5 文件夹
snapshot_download(
    repo_id='BAAI/bge-small-zh-v1.5',
    local_dir='./models/bge-small-zh-v1.5',
    local_dir_use_symlinks=False,  # 不要用软链接，直接复制真实文件
    ignore_patterns=["*.h5", "*.ot", "*.msgpack"]  # 忽略不需要的冗余权重格式，省空间
)
print("下载完成！")