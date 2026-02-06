#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
my_exam.py - SciFact数据集评估
使用Fixed-Size Chunking进行文档切分，并通过BEIR评价器计算相似度指标
"""

import sys
import os
import json
import numpy as np
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker
from src.evaluators import BEIREvaluator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SimpleEmbeddingModel:
    """简单的TF-IDF嵌入模型（不需要从网络下载）"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=384,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        self.is_fitted = False
    
    def fit(self, texts):
        """训练TF-IDF模型"""
        self.vectorizer.fit(texts)
        self.is_fitted = True
        return self
    
    def encode(self, texts, batch_size=128, show_progress_bar=False, convert_to_numpy=True):
        """编码文本为向量"""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before encoding")
        
        embeddings = self.vectorizer.transform(texts)
        
        if convert_to_numpy:
            embeddings = embeddings.toarray()
        
        return embeddings


def load_scifact_data(data_path):
    """
    加载本地SciFact数据集
    
    Args:
        data_path: scifact数据集路径
    
    Returns:
        corpus, queries, qrels
    """
    print(f"Loading SciFact data from {data_path}...")
    
    # 加载corpus
    corpus = {}
    corpus_file = os.path.join(data_path, 'corpus.jsonl')
    with open(corpus_file, 'r', encoding='utf-8') as f:
        for line in f:
            doc = json.loads(line)
            corpus[doc['_id']] = doc
    
    print(f"Loaded {len(corpus)} documents from corpus")
    
    # 加载queries
    queries = {}
    queries_file = os.path.join(data_path, 'queries.jsonl')
    with open(queries_file, 'r', encoding='utf-8') as f:
        for line in f:
            query = json.loads(line)
            queries[query['_id']] = query
    
    print(f"Loaded {len(queries)} queries")
    
    # 加载qrels (test split)
    qrels = {}
    qrels_file = os.path.join(data_path, 'qrels', 'test.tsv')
    with open(qrels_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('query-id'):
                continue
            query_id, corpus_id, score = line.strip().split('\t')
            query_id = str(query_id)
            corpus_id = str(corpus_id)
            if query_id not in qrels:
                qrels[query_id] = {}
            qrels[query_id][corpus_id] = int(score)
    
    print(f"Loaded {len(qrels)} relevance judgments")
    
    return corpus, queries, qrels


def save_chunked_data(chunked_corpus, config, output_dir='experiments/chunked_data'):
    """
    保存切分后的数据为结构化文件
    
    Args:
        chunked_corpus: 切分后的语料库
        config: 切分器配置
        output_dir: 输出目录
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成文件名（使用chunking和参数进行命名）
    chunker_type = config.get('chunker_type', 'fixed_size')
    chunk_size = config.get('chunk_size', 512)
    chunk_overlap = config.get('chunk_overlap', 0)
    
    filename = f"{chunker_type}_size{chunk_size}_overlap{chunk_overlap}.jsonl"
    output_path = os.path.join(output_dir, filename)
    
    # 保存数据
    with open(output_path, 'w', encoding='utf-8') as f:
        for chunk_id, chunk_data in chunked_corpus.items():
            f.write(json.dumps(chunk_data, ensure_ascii=False) + '\n')
    
    print(f"\nSaved {len(chunked_corpus)} chunks to {output_path}")
    
    # 同时保存统计信息
    stats_file = output_path.replace('.jsonl', '_stats.json')
    stats = {
        'config': config,
        'num_chunks': len(chunked_corpus),
        'timestamp': datetime.now().isoformat(),
        'chunk_lengths': [len(doc['text']) for doc in chunked_corpus.values()]
    }
    stats['avg_length'] = float(np.mean(stats['chunk_lengths'])) if stats['chunk_lengths'] else 0
    stats['std_length'] = float(np.std(stats['chunk_lengths'])) if stats['chunk_lengths'] else 0
    stats['min_length'] = int(np.min(stats['chunk_lengths'])) if stats['chunk_lengths'] else 0
    stats['max_length'] = int(np.max(stats['chunk_lengths'])) if stats['chunk_lengths'] else 0
    
    with open(stats_file, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    
    print(f"Saved statistics to {stats_file}")
    
    return output_path, stats_file


def chunk_corpus(corpus, chunker):
    """
    切分语料库
    
    Args:
        corpus: 原始语料库
        chunker: 切分器实例
    
    Returns:
        切分后的语料库
    """
    chunked_corpus = {}
    
    from tqdm import tqdm
    
    for doc_id, doc in tqdm(corpus.items(), desc="Chunking corpus"):
        text = doc.get('text', '')
        if not text:
            continue
        
        # 设置文档ID
        chunker.config['doc_id'] = doc_id
        
        # 切分
        chunks = chunker.chunk(text)
        
        # 添加到chunked_corpus
        for chunk in chunks:
            chunked_corpus[chunk.chunk_id] = {
                '_id': chunk.chunk_id,
                'title': doc.get('title', ''),
                'text': chunk.content,
                'metadata': chunk.metadata
            }
    
    return chunked_corpus


def evaluate_scifact_with_beir(corpus, queries, qrels, chunked_corpus, embedding_model, alpha=0.5):
    """
    使用BEIR评价器进行评估
    
    Args:
        corpus: 原始语料库
        queries: 查询
        qrels: 相关性标注
        chunked_corpus: 切分后的语料库
        embedding_model: 嵌入模型
        alpha: 混合检索的alpha参数
    
    Returns:
        评估指标
    """
    from src.evaluators.hybrid_retrieval import HybridRetrieval
    from beir.retrieval.evaluation import EvaluateRetrieval
    from tqdm import tqdm
    
    print(f"\n{'='*60}")
    print("Evaluating with BEIR")
    print(f"{'='*60}")
    
    # 创建混合检索器
    retriever = HybridRetrieval(
        alpha=alpha,
        embedding_model=embedding_model
    )
    
    # 索引chunks
    print(f"\nIndexing {len(chunked_corpus)} chunks...")
    chunk_texts = [chunk['text'] for chunk in chunked_corpus.values()]
    chunk_ids = list(chunked_corpus.keys())
    retriever.index_documents(chunk_texts, chunk_ids)
    
    # 检索
    print(f"\nRetrieving for {len(queries)} queries...")
    retrieval_results = {}
    for query_id, query_data in tqdm(queries.items(), desc="Retrieving"):
        query_text = query_data['text']
        results = retriever.retrieve(query_text, top_k=10)
        retrieval_results[query_id] = {doc_id: score for doc_id, score in results}
    
    # 评价 - 只评估qrels和queries共有的查询
    print(f"\nEvaluating...")
    # 过滤出qrels和queries共有的查询ID
    common_query_ids = set(qrels.keys()) & set(queries.keys())
    print(f"Evaluating on {len(common_query_ids)} common queries")
    
    # 过滤qrels和retrieval_results
    filtered_qrels = {qid: qrels[qid] for qid in common_query_ids}
    filtered_retrieval_results = {qid: retrieval_results[qid] for qid in common_query_ids}
    
    evaluator = EvaluateRetrieval(None, score_function="cos_sim")
    ndcg, _map, recall, precision = evaluator.evaluate(filtered_qrels, filtered_retrieval_results, [1, 3, 5, 10])
    mrr = evaluator.evaluate_custom(filtered_qrels, filtered_retrieval_results, [1, 3, 5, 10], metric="mrr")
    
    metrics = {
        'ndcg': ndcg,
        'map': _map,
        'recall': recall,
        'precision': precision,
        'mrr': mrr
    }
    
    return metrics


def print_evaluation_results(metrics, chunker_config):
    """打印评估结果"""
    print(f"\n{'='*60}")
    print("Evaluation Results")
    print(f"{'='*60}")
    
    print(f"\nChunking Configuration:")
    print(f"  Chunker Type: {chunker_config.get('chunker_type', 'fixed_size')}")
    print(f"  Chunk Size: {chunker_config.get('chunk_size', 512)}")
    print(f"  Chunk Overlap: {chunker_config.get('chunk_overlap', 0)}")
    
    print(f"\nRetrieval Metrics:")
    
    for k in [1, 3, 5, 10]:
        print(f"\n  Top-{k} Metrics:")
        print(f"    NDCG@{k}: {metrics['ndcg'][f'NDCG@{k}']:.4f}")
        print(f"    Recall@{k}: {metrics['recall'][f'Recall@{k}']:.4f}")
        # 检查precision的键名格式
        precision_key = f'P@{k}' if f'P@{k}' in metrics['precision'] else f'Precision@{k}'
        if precision_key in metrics['precision']:
            print(f"    Precision@{k}: {metrics['precision'][precision_key]:.4f}")
    
    # MRR - 检查MRR的键名格式
    mrr_key = 'mrr' if 'mrr' in metrics['mrr'] else list(metrics['mrr'].keys())[0]
    print(f"\n  MRR:")
    print(f"    {mrr_key}: {metrics['mrr'][mrr_key]:.4f}")


def main():
    """主函数"""
    print("\n" + "="*60)
    print("SciFact Dataset Evaluation with Fixed-Size Chunking")
    print("="*60)
    
    # 1. 定义Fixed-Size Chunking参数
    chunker_config = {
        'chunker_type': 'fixed_size',
        'chunk_size': 512,
        'chunk_overlap': 0.2,
        'use_token_counting': False
    }
    
    print(f"\nChunking Configuration:")
    print(f"  Type: Fixed-Size")
    print(f"  Chunk Size: {chunker_config['chunk_size']}")
    print(f"  Overlap: {chunker_config['chunk_overlap']}")
    
    # 2. 加载SciFact数据
    data_path = 'datasets/scifact'
    corpus, queries, qrels = load_scifact_data(data_path)
    
    # 3. 创建FixedSizeChunker
    chunker = create_chunker('fixed_size', chunker_config)
    
    # 4. 切分语料库
    print(f"\n{'='*60}")
    print("Chunking Corpus")
    print(f"{'='*60}")
    chunked_corpus = chunk_corpus(corpus, chunker)
    
    chunk_lengths = [len(doc['text']) for doc in chunked_corpus.values()]
    print(f"\nCreated {len(chunked_corpus)} chunks from {len(corpus)} documents")
    print(f"  Avg chunk length: {np.mean(chunk_lengths):.1f}")
    print(f"  Std chunk length: {np.std(chunk_lengths):.1f}")
    
    # 5. 保存切分后的数据
    print(f"\n{'='*60}")
    print("Saving Chunked Data")
    print(f"{'='*60}")
    output_file, stats_file = save_chunked_data(chunked_corpus, chunker_config)
    
    # 6. 创建嵌入模型（向量化）
    print(f"\n{'='*60}")
    print("Loading Embedding Model")
    print(f"{'='*60}")
    print("\nLoading TF-IDF embedding model (no download required)")
    embedding_model = SimpleEmbeddingModel()
    
    # 在切分后的数据上训练TF-IDF模型
    chunk_texts = [chunk['text'] for chunk in chunked_corpus.values()]
    embedding_model.fit(chunk_texts)
    print(f"Model fitted on {len(chunk_texts)} chunks")
    
    # 7. 使用BEIR评价器进行评估
    metrics = evaluate_scifact_with_beir(
        corpus=corpus,
        queries=queries,
        qrels=qrels,
        chunked_corpus=chunked_corpus,
        embedding_model=embedding_model,
        alpha=0.5
    )
    
    # 8. 打印评估结果
    print_evaluation_results(metrics, chunker_config)
    
    # 9. 保存评估结果
    results_file = output_file.replace('.jsonl', '_results.json')
    results = {
        'config': chunker_config,
        'metrics': metrics,
        'timestamp': datetime.now().isoformat()
    }
    
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nSaved evaluation results to {results_file}")
    
    print(f"\n{'='*60}")
    print("Evaluation Complete!")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()