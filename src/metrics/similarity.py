from typing import List, Tuple, Dict, Any
import numpy as np
from scipy.spatial.distance import cosine


class SimilarityMetrics:
    """相似度计算指标"""
    
    @staticmethod
    def cosine_similarity(embedding1: np.ndarray, 
                       embedding2: np.ndarray) -> float:
        """
        计算余弦相似度
        
        Args:
            embedding1: 第一个嵌入向量
            embedding2: 第二个嵌入向量
        
        Returns:
            相似度分数 (0-1)
        """
        # cosine函数返回距离，需要转换为相似度
        return float(1 - cosine(embedding1, embedding2))
    
    @staticmethod
    def compute_cosine_matrix(query_embeddings: np.ndarray,
                           doc_embeddings: np.ndarray) -> np.ndarray:
        """
        计算查询和文档的余弦相似度矩阵
        
        Args:
            query_embeddings: 查询嵌入矩阵 (n_queries, dim)
            doc_embeddings: 文档嵌入矩阵 (n_docs, dim)
        
        Returns:
            相似度矩阵 (n_queries, n_docs)
        """
        # 归一化
        query_norm = query_embeddings / np.linalg.norm(query_embeddings, axis=1, keepdims=True)
        doc_norm = doc_embeddings / np.linalg.norm(doc_embeddings, axis=1, keepdims=True)
        
        # 点积得到余弦相似度
        return np.dot(query_norm, doc_norm.T)
    
    @staticmethod
    def dot_product(embedding1: np.ndarray,
                  embedding2: np.ndarray) -> float:
        """
        计算点积
        
        Args:
            embedding1: 第一个嵌入向量
            embedding2: 第二个嵌入向量
        
        Returns:
            点积分数
        """
        return float(np.dot(embedding1, embedding2))
    
    @staticmethod
    def compute_dot_product_matrix(query_embeddings: np.ndarray,
                                doc_embeddings: np.ndarray) -> np.ndarray:
        """
        计算点积矩阵
        
        Args:
            query_embeddings: 查询嵌入矩阵 (n_queries, dim)
            doc_embeddings: 文档嵌入矩阵 (n_docs, dim)
        
        Returns:
            点积矩阵 (n_queries, n_docs)
        """
        return np.dot(query_embeddings, doc_embeddings.T)