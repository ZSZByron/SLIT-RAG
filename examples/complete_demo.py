#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整使用示例
演示系统各个模块的使用方法
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker
from src.metrics import SimilarityMetrics
from src.utils import TextPreprocessor

# 示例文本
SAMPLE_TEXT = """
Machine learning is a subset of artificial intelligence (AI) that provides systems the ability to automatically learn and improve from experience without being explicitly programmed. Machine learning algorithms build a mathematical model based on sample data, known as training data, in order to make predictions or decisions without being explicitly programmed.

The process of learning begins with observations or data, such as examples, direct experience, or instruction, in order to look for patterns in data and make better decisions in future based on the examples that we provide. The primary aim is to allow computers to learn automatically without human intervention or assistance and adjust actions accordingly.

Some machine learning methods include supervised learning, unsupervised learning, and reinforcement learning. Supervised learning algorithms build a mathematical model of a set of data that contains both the inputs and the desired outputs. Unsupervised learning algorithms take a set of data that contains only inputs, and find structure in data, like grouping or clustering of data points.

Deep learning is part of a broader family of machine learning methods based on artificial neural networks with representation learning. Learning can be supervised, semi-supervised or unsupervised.
"""

def demo_text_processing():
    """演示文本预处理功能"""
    print("\n" + "="*60)
    print("1. 文本预处理演示")
    print("="*60)
    
    # 清理文本
    cleaned_text = TextPreprocessor.clean_text(SAMPLE_TEXT)
    print(f"原始文本长度: {len(SAMPLE_TEXT)}")
    print(f"清理后长度: {len(cleaned_text)}")
    print(f"清理后文本: {cleaned_text[:100]}...")
    
    # 分词
    tokens = TextPreprocessor.tokenize(cleaned_text)
    print(f"\n词汇数量: {len(tokens)}")
    print(f"前10个词: {tokens[:10]}")
    
    # token估算
    token_count = TextPreprocessor.count_tokens(cleaned_text)
    print(f"\n估算token数: {token_count}")


def demo_chunkers():
    """演示所有切分器"""
    print("\n" + "="*60)
    print("2. 切分器演示")
    print("="*60)
    
    # 定义切分器配置
    chunker_configs = {
        'fixed_size': {
            'chunk_size': 256,
            'chunk_overlap': 0.1,
            'doc_id': 'ml_intro'
        },
        'recursive': {
            'chunk_size': 512,
            'chunk_overlap': 0.2,
            'separators': ["\n\n", "\n", " ", ""],
            'doc_id': 'ml_intro'
        },
        'sliding_window': {
            'window_size': 400,
            'stride': 200,
            'unit': 'characters',
            'doc_id': 'ml_intro'
        },
        'sentence': {
            'max_sentences': 3,
            'min_sentences': 1,
            'tokenizer': 'regex',
            'doc_id': 'ml_intro'
        }
    }
    
    for chunker_type, config in chunker_configs.items():
        print(f"\n--- {chunker_type.upper()} 切分器 ---")
        
        # 创建切分器
        chunker = create_chunker(chunker_type, config)
        
        # 切分文本
        chunks = chunker.chunk(SAMPLE_TEXT)
        
        # 获取统计信息
        metadata = chunker.get_chunk_metadata(SAMPLE_TEXT)
        
        print(f"块数: {metadata['num_chunks']}")
        print(f"平均长度: {metadata['avg_chunk_length']:.1f}")
        print(f"标准差: {metadata['std_chunk_length']:.1f}")
        print(f"最小长度: {metadata['min_chunk_length']}")
        print(f"最大长度: {metadata['max_chunk_length']}")
        
        # 显示前3个块
        for i, chunk in enumerate(chunks[:3]):
            preview = chunk.content[:100] + "..." if len(chunk.content) > 100 else chunk.content
            print(f"\n块 {i+1} (ID: {chunk.chunk_id}):")
            print(f"  长度: {len(chunk.content)}")
            print(f"  内容: {preview}")


def demo_similarity():
    """演示相似度计算"""
    print("\n" + "="*60)
    print("3. 相似度计算演示")
    print("="*60)
    
    # 简单的文本向量模拟
    text1 = "Machine learning algorithms"
    text2 = "Machine learning methods"
    text3 = "Deep learning techniques"
    
    # 简单的向量表示（实际应用中应使用嵌入模型）
    vec1 = [1, 0, 1, 1, 0, 0, 0]  # machine, learning, algorithms
    vec2 = [1, 0, 1, 0, 1, 0, 0]  # machine, learning, methods
    vec3 = [0, 1, 0, 0, 1, 1, 0]  # deep, learning, techniques
    
    import numpy as np
    vec1, vec2, vec3 = np.array(vec1), np.array(vec2), np.array(vec3)
    
    # 计算余弦相似度
    sim12 = SimilarityMetrics.cosine_similarity(vec1, vec2)
    sim13 = SimilarityMetrics.cosine_similarity(vec1, vec3)
    sim23 = SimilarityMetrics.cosine_similarity(vec2, vec3)
    
    print(f"文本1 vs 文本2 相似度: {sim12:.4f}")
    print(f"文本1 vs 文本3 相似度: {sim13:.4f}")
    print(f"文本2 vs 文本3 相似度: {sim23:.4f}")
    
    # 批量计算
    all_vecs = np.array([vec1, vec2, vec3])
    similarity_matrix = SimilarityMetrics.compute_cosine_matrix(all_vecs, all_vecs)
    
    print("\n相似度矩阵:")
    print("        文本1    文本2    文本3")
    for i, row in enumerate(similarity_matrix):
        print(f"文本{i+1}  {row[0]:.4f}    {row[1]:.4f}    {row[2]:.4f}")


def demo_evaluation():
    """演示BEIR评价（需要完整依赖）"""
    print("\n" + "="*60)
    print("4. BEIR评价演示")
    print("="*60)
    
    try:
        # 尝试导入BEIR相关模块
        from src.evaluators import BEIREvaluator
        print("✓ BEIR评价器模块可用")
        
        # 提供使用示例
        print("\n使用示例代码:")
        print("""
# 1. 创建切分器
from src.chunkers import FixedSizeChunker
chunker = FixedSizeChunker({
    'chunk_size': 512,
    'chunk_overlap': 0.2
})

# 2. 创建嵌入模型
from sentence_transformers import SentenceTransformer
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# 3. 创建评价器
from src.evaluators import BEIREvaluator
evaluator = BEIREvaluator(
    chunker=chunker,
    embedding_model=embedding_model,
    alpha=0.5
)

# 4. 运行评价
results = evaluator.evaluate_dataset('scifact')
evaluator.print_results('scifact')
        """)
        
    except ImportError as e:
        print(f"⚠️ BEIR评价器模块不可用: {e}")
        print("请安装依赖: pip install beir sentence-transformers")


def demo_complete_workflow():
    """演示完整工作流程"""
    print("\n" + "="*60)
    print("5. 完整工作流程演示")
    print("="*60)
    
    print("\n完整使用流程:")
    print("1. 文本预处理")
    print("2. 创建切分器")
    print("3. 切分文本")
    print("4. 创建检索器")
    print("5. 索引文档")
    print("6. 执行检索")
    print("7. 评价结果")
    
    print("\n代码示例:")
    print("""
# 1. 文本预处理
from src.utils import TextPreprocessor
cleaned_text = TextPreprocessor.clean_text(raw_text)

# 2. 创建切分器
from src.chunkers import create_chunker
chunker = create_chunker('recursive', {
    'chunk_size': 512,
    'chunk_overlap': 0.2
})

# 3. 切分文本
chunks = chunker.chunk(cleaned_text)
chunk_texts = [chunk.content for chunk in chunks]
chunk_ids = [chunk.chunk_id for chunk in chunks]

# 4. 创建混合检索器
from src.evaluators import HybridRetrieval
from sentence_transformers import SentenceTransformer
retriever = HybridRetrieval(
    alpha=0.3,
    embedding_model=SentenceTransformer('all-MiniLM-L6-v2')
)

# 5. 索引文档
retriever.index_documents(chunk_texts, chunk_ids)

# 6. 执行检索
query = "What is machine learning?"
results = retriever.retrieve(query, top_k=10)

# 7. 处理结果
for doc_id, score in results:
    print(f"文档ID: {doc_id}, 分数: {score:.4f}")
    """)


def main():
    """主函数"""
    print("\n" + "="*60)
    print("文本切分验证系统 - 完整使用示例")
    print("="*60)
    
    # 1. 文本预处理演示
    demo_text_processing()
    
    # 2. 切分器演示
    demo_chunkers()
    
    # 3. 相似度计算演示
    demo_similarity()
    
    # 4. BEIR评价演示
    demo_evaluation()
    
    # 5. 完整工作流程演示
    demo_complete_workflow()
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    
    print("\n下一步操作:")
    print("1. 运行单元测试: python tests/test_chunkers.py")
    print("2. 运行原型演示: python experiments/prototype_demo.py")
    print("3. 检查环境: python check_environment.py")
    print("4. 查看文档: README.md, PROJECT_REQUIREMENTS.md")
    print("5. 安装依赖: pip install -r requirements.txt")


if __name__ == "__main__":
    main()
