from typing import List, Dict, Any, Tuple
import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.preprocessing import normalize

from ..metrics.similarity import SimilarityMetrics


class HybridRetrieval:
    """混合检索：结合BM25和向量检索"""
    
    def __init__(self, 
                 alpha: float = 0.5,
                 embedding_model=None,
                 normalize_scores: bool = True):
        """
        初始化混合检索
        
        Args:
            alpha: BM25权重（0-1），向量权重为(1-alpha)
            embedding_model: 嵌入模型实例
            normalize_scores: 是否归一化分数
        """
        self.alpha = alpha
        self.embedding_model = embedding_model
        self.normalize_scores = normalize_scores
        self.similarity_metrics = SimilarityMetrics()
        
        self.bm25_index = None
        self.doc_embeddings = None
        self.tokenized_corpus = None
        self.doc_texts = None
    
    def index_documents(self, documents: List[str], 
                       doc_ids: List[str] = None):
        """
        索引文档
        
        Args:
            documents: 文档列表
            doc_ids: 文档ID列表（可选）
        """
        self.doc_texts = documents
        
        if doc_ids is None:
            self.doc_ids = [f"doc_{i}" for i in range(len(documents))]
        else:
            self.doc_ids = doc_ids
        
        # 简单的tokenization（原型）
        self.tokenized_corpus = [doc.split() for doc in documents]
        
        # 创建BM25索引
        self.bm25_index = BM25Okapi(self.tokenized_corpus)
        
        # 生成文档嵌入
        if self.embedding_model:
            self.doc_embeddings = self._compute_embeddings(documents)
        else:
            self.doc_embeddings = None
    
    def _compute_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        计算文本嵌入
        
        Args:
            texts: 文本列表
        
        Returns:
            嵌入矩阵
        """
        if self.embedding_model is None:
            raise ValueError("Embedding model not provided")
        
        embeddings = self.embedding_model.encode(
            texts,
            batch_size=128,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        return embeddings
    
    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        检索相关文档
        
        Args:
            query: 查询文本
            top_k: 返回前k个结果
        
        Returns:
            (doc_id, score) 列表
        """
        # BM25分数
        tokenized_query = query.split()
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        
        # 向量检索分数
        vector_scores = np.zeros(len(self.doc_texts))
        if self.doc_embeddings is not None:
            query_embedding = self._compute_embeddings([query])[0]
            vector_scores = self.similarity_metrics.compute_cosine_matrix(
                query_embedding.reshape(1, -1),
                self.doc_embeddings
            )[0]
        
        # 归一化分数
        if self.normalize_scores:
            bm25_scores = normalize(bm25_scores.reshape(1, -1), norm='max')[0]
            if np.max(vector_scores) > 0:
                vector_scores = normalize(vector_scores.reshape(1, -1), norm='max')[0]
        
        # 混合分数
        hybrid_scores = self.alpha * bm25_scores + (1 - self.alpha) * vector_scores
        
        # 获取top-k
        top_indices = np.argsort(hybrid_scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            results.append((self.doc_ids[idx], float(hybrid_scores[idx])))
        
        return results
    
    def batch_retrieve(self, 
                      queries: List[str], 
                      top_k: int = 10) -> Dict[str, List[Tuple[str, float]]]:
        """
        批量检索
        
        Args:
            queries: 查询列表
            top_k: 每个查询返回前k个结果
        
        Returns:
            {query_id: [(doc_id, score), ...]} 字典
        """
        results = {}
        for i, query in enumerate(queries):
            query_id = f"query_{i}"
            results[query_id] = self.retrieve(query, top_k)
        
        return results