"""
faiss 安装与初始化
"""

import faiss
import numpy as np
print(faiss.__version__) # 1.16.1

dimension = 4 # 向量维度
index = faiss.IndexFlatL2(dimension) 
print(index.ntotal) # 0

vectors = np.array([
    [0.1, 0.2, 0.3, 0.4],
    [0.5, 0.6, 0.7, 0.8],
]).astype('float32')

index.add(vectors)
print(index.ntotal)  # 2


# 相似度检索
query = np.array([
    [0.1,0.2,0.31, 0.39],
]).astype('float32')



distance, indices = index.search(
   query,
    k=2
)
# embedding : 文本---》向量
# faiss : 向量数据库）保存向量， 快速检索

print(indices) # [[0 1]]
print(distance) # [[2.0000021e-04 6.4020002e-01]]