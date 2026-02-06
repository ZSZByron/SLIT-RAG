from typing import Dict, List, Any, Tuple
import numpy as np
from tqdm import tqdm

from beir import util, LoggingHandler
from beir.datasets.data_loader import GenericDataLoader
from beir.retrieval.evaluation import EvaluateRetrieval

from ..chunkers import create_chunker, BaseChunker
from .hybrid_retrieval import HybridRetrieval


class BEIREvaluator:
    """BEIR数据集评价器"""
    
    def __init__(self,
                 chunker: BaseChunker,
                 embedding_model,
                 alpha: float = 0.5):
        """
        初始化BEIR评价器
        
        Args:
            chunker: 切分器实例
            embedding_model: 嵌入模型
            alpha: 混合检索的alpha参数
        """
        self.chunker = chunker
        self.embedding_model = embedding_model
        self.alpha = alpha
        self.results = {}
    
    def evaluate_dataset(self,
                      dataset_name: str,
                      split: str = "test",
                      top_k: int = 10,
                      use_chunk_mapping: bool = True) -> Dict[str, Any]:
        """
        在BEIR数据集上评价

        Args:
            dataset_name: 数据集名称（如"scifact"）
            split: 数据集分割
            top_k: 检索返回的文档数
            use_chunk_mapping: 是否将块级结果映射到文档级（默认True）

        Returns:
            评价指标字典
        """
        print(f"\n{'='*60}")
        print(f"Evaluating on {dataset_name}")
        print(f"{'='*60}")
        
        # 1. 下载数据集
        url = f"https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/{dataset_name}.zip"
        data_path = util.download_and_unzip(url, "./datasets")
        
        # 2. 加载数据
        corpus, queries, qrels = GenericDataLoader(data_folder=data_path).load(split=split)
        
        print(f"Corpus size: {len(corpus)}")
        print(f"Queries: {len(queries)}")
        
        # 3. 切分corpus
        print(f"\nChunking corpus with {self.chunker.__class__.__name__}...")
        chunked_corpus = self._chunk_corpus(corpus)
        print(f"Created {len(chunked_corpus)} chunks from {len(corpus)} documents")
        
        # 4. 创建混合检索器
        retriever = HybridRetrieval(
            alpha=self.alpha,
            embedding_model=self.embedding_model
        )
        
        # 5. 索引chunks
        print(f"\nIndexing {len(chunked_corpus)} chunks...")
        chunk_texts = [chunk['text'] for chunk in chunked_corpus.values()]
        chunk_ids = list(chunked_corpus.keys())
        retriever.index_documents(chunk_texts, chunk_ids)
        
        # 6. 检索
        print(f"\nRetrieving for {len(queries)} queries...")
        retrieval_results = {}
        for query_id, query_text in tqdm(queries.items(), desc="Retrieving"):
            results = retriever.retrieve(query_text, top_k=top_k)
            retrieval_results[query_id] = {doc_id: score for doc_id, score in results}
        
        # 7. 评价
        print(f"\nEvaluating...")
        evaluator = EvaluateRetrieval(None, score_function="cos_sim")

        # 如果需要，将块级结果映射到文档级
        results_for_eval = retrieval_results
        if use_chunk_mapping:
            print("Mapping chunk-level results to document-level...")
            results_for_eval = self._map_chunk_results_to_docs(retrieval_results)

        ndcg, _map, recall, precision = evaluator.evaluate(qrels, results_for_eval, [1, 3, 5, 10])
        mrr = evaluator.evaluate_custom(qrels, results_for_eval, [1, 3, 5, 10], metric="mrr")
        
        # 8. 整理结果
        metrics = {
            'dataset': dataset_name,
            'chunker': self.chunker.__class__.__name__,
            'alpha': self.alpha,
            'chunk_stats': self._compute_chunk_stats(chunked_corpus),
            'ndcg': ndcg,
            'map': _map,
            'recall': recall,
            'precision': precision,
            'mrr': mrr
        }
        
        self.results[dataset_name] = metrics
        
        return metrics
    
    def _chunk_corpus(self, corpus: Dict[str, Dict[str, str]]) -> Dict[str, Dict]:
        """
        切分语料库
        
        Args:
            corpus: {doc_id: {"_id": ..., "title": ..., "text": ...}}
        
        Returns:
            {chunk_id: {"_id": ..., "title": ..., "text": ...}}
        """
        chunked_corpus = {}
        
        for doc_id, doc in tqdm(corpus.items(), desc="Chunking"):
            text = doc.get('text', '')
            if not text:
                continue
            
            # 设置文档ID
            self.chunker.config['doc_id'] = doc_id
            
            # 切分
            chunks = self.chunker.chunk(text)
            
            # 添加到chunked_corpus
            for chunk in chunks:
                chunked_corpus[chunk.chunk_id] = {
                    '_id': chunk.chunk_id,
                    'title': doc.get('title', ''),
                    'text': chunk.content,
                    'metadata': chunk.metadata
                }
        
        return chunked_corpus

    def _map_chunk_results_to_docs(self,
                                  retrieval_results: Dict[str, Dict[str, float]]) -> Dict[str, Dict[str, float]]:
        """
        将块级检索结果映射到文档级

        由于BEIR的qrels是基于文档级别的，而我们的检索返回的是块级别的结果，
        需要将同一文档的所有块的分数聚合到文档级别。

        Args:
            retrieval_results: {query_id: {chunk_id: score}} 块级检索结果

        Returns:
            {query_id: {doc_id: aggregated_score}} 文档级检索结果
        """
        doc_results = {}

        for query_id, chunk_scores in retrieval_results.items():
            doc_scores = {}

            for chunk_id, score in chunk_scores.items():
                # 从块ID中提取原始文档ID
                # 块ID格式为 "doc123_0"，我们需要提取 "doc123"
                original_doc_id = chunk_id.rsplit('_', 1)[0]

                # 使用同一文档的所有块中的最高分
                if original_doc_id in doc_scores:
                    doc_scores[original_doc_id] = max(doc_scores[original_doc_id], score)
                else:
                    doc_scores[original_doc_id] = score

            doc_results[query_id] = doc_scores

        return doc_results

    def _compute_chunk_stats(self, chunked_corpus: Dict) -> Dict[str, Any]:
        """计算块统计信息"""
        chunk_lengths = [len(doc['text']) for doc in chunked_corpus.values()]
        
        return {
            'num_chunks': len(chunked_corpus),
            'avg_length': np.mean(chunk_lengths) if chunk_lengths else 0,
            'std_length': np.std(chunk_lengths) if chunk_lengths else 0,
            'min_length': np.min(chunk_lengths) if chunk_lengths else 0,
            'max_length': np.max(chunk_lengths) if chunk_lengths else 0
        }
    
    def print_results(self, dataset_name: str):
        """打印评价结果"""
        if dataset_name not in self.results:
            print(f"No results for {dataset_name}")
            return
        
        metrics = self.results[dataset_name]
        
        print(f"\n{'='*60}")
        print(f"Results for {dataset_name}")
        print(f"{'='*60}")
        print(f"\nChunker: {metrics['chunker']}")
        print(f"Alpha: {metrics['alpha']}")
        print(f"\nChunk Statistics:")
        print(f"  Number of chunks: {metrics['chunk_stats']['num_chunks']}")
        print(f"  Avg length: {metrics['chunk_stats']['avg_length']:.1f}")
        print(f"  Std length: {metrics['chunk_stats']['std_length']:.1f}")
        print(f"\nRetrieval Metrics:")
        
        for k in [1, 3, 5, 10]:
            print(f"  NDCG@{k}: {metrics['ndcg'][f'NDCG@{k}']:.4f}")
            print(f"  Recall@{k}: {metrics['recall'][f'Recall@{k}']:.4f}")
            print(f"  Precision@{k}: {metrics['precision'][f'Precision@{k}']:.4f}")
        
        print(f"\nMRR: {metrics['mrr']['mrr']:.4f}")