"""
Text Chunking Validator - Prototype Demo
演示4种切分方法的基本功能
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker


# 示例文本
SAMPLE_TEXT = """
Machine learning is a subset of artificial intelligence (AI) that provides systems the ability to automatically learn and improve from experience without being explicitly programmed. Machine learning algorithms build a model based on sample data, known as training data, in order to make predictions or decisions without being explicitly programmed.

The process of learning begins with observations or data, such as examples, direct experience, or instruction, in order to look for patterns in data and make better decisions in the future based on the examples that we provide. The primary aim is to allow the computers to learn automatically without human intervention or assistance and adjust actions accordingly.

Some machine learning methods include supervised learning, unsupervised learning, and reinforcement learning. Supervised learning algorithms build a mathematical model of a set of data that contains both the inputs and the desired outputs. Unsupervised learning algorithms take a set of data that contains only inputs, and find structure in the data, like grouping or clustering of data points.

Deep learning is part of a broader family of machine learning methods based on artificial neural networks with representation learning. Learning can be supervised, semi-supervised or unsupervised.
"""


def demo_chunker(chunker_type: str, config: dict, text: str = SAMPLE_TEXT):
    """
    演示单个切分器
    
    Args:
        chunker_type: 切分器类型
        config: 配置字典
        text: 待切分文本
    """
    print(f"\n{'='*80}")
    print(f"Testing: {chunker_type.upper()} Chunker")
    print(f"{'='*80}")
    print(f"\nConfig: {config}")
    
    # 创建切分器
    chunker = create_chunker(chunker_type, config)
    
    # 切分文本
    chunks = chunker.chunk(text)
    
    # 获取元数据
    metadata = chunker.get_chunk_metadata(text)
    
    # 打印结果
    print(f"\n[OK] Created {metadata['num_chunks']} chunks")
    print(f"  Average chunk length: {metadata['avg_chunk_length']:.1f} characters")
    print(f"  Chunk length std: {metadata['std_chunk_length']:.1f}")
    print(f"  Min chunk length: {metadata['min_chunk_length']}")
    print(f"  Max chunk length: {metadata['max_chunk_length']}")
    
    print(f"\n{'-'*80}")
    print("First 3 chunks preview:")
    print(f"{'-'*80}")
    
    for i, chunk in enumerate(chunks[:3]):
        preview = chunk.content[:150] + "..." if len(chunk.content) > 150 else chunk.content
        print(f"\nChunk {i+1} (ID: {chunk.chunk_id}):")
        print(f"  Length: {len(chunk.content)} chars")
        print(f"  Preview: {preview}")
        print(f"  Metadata: {chunk.metadata}")
    
    if metadata['num_chunks'] > 3:
        print(f"\n... and {metadata['num_chunks'] - 3} more chunks")


def main():
    """主函数：演示所有切分方法"""
    print("\n" + "="*80)
    print(" " * 20 + "TEXT CHUNKING VALIDATOR - PROTOTYPE")
    print("="*80)
    print("\nThis demo showcases 4 rule-based chunking strategies:")
    print("1. Fixed-Size Chunking")
    print("2. Recursive Chunking")
    print("3. Sliding Window Chunking")
    print("4. Sentence-Based Chunking")
    
    # 1. Fixed-Size Chunking
    demo_chunker(
        'fixed_size',
        {
            'chunk_size': 256,
            'chunk_overlap': 0.1,
            'doc_id': 'sample_doc'
        }
    )
    
    # 2. Recursive Chunking
    demo_chunker(
        'recursive',
        {
            'chunk_size': 512,
            'chunk_overlap': 0.2,
            'separators': ["\n\n", "\n", " ", ""],
            'doc_id': 'sample_doc'
        }
    )
    
    # 3. Sliding Window Chunking
    demo_chunker(
        'sliding_window',
        {
            'window_size': 400,
            'stride': 200,
            'unit': 'characters',
            'doc_id': 'sample_doc'
        }
    )
    
    # 4. Sentence-Based Chunking
    demo_chunker(
        'sentence',
        {
            'max_sentences': 3,
            'min_sentences': 1,
            'tokenizer': 'regex',
            'doc_id': 'sample_doc'
        }
    )
    
    print("\n" + "="*80)
    print(" " * 30 + "DEMO COMPLETED")
    print("="*80)
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Integrate BEIR datasets for evaluation")
    print("3. Add embedding models for semantic retrieval")
    print("4. Implement hybrid evaluation (BM25 + Cosine)")
    print("5. Add visualization and reporting components")
    print("\nSee README.md for complete project structure!")


if __name__ == "__main__":
    main()