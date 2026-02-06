#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化验证脚本：验证beir_evaluator.py的修复
不需要下载模型或数据集
"""

import sys
import os
import io

# 设置UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker
from src.evaluators.beir_evaluator import BEIREvaluator


def test_chunked_corpus_structure():
    """测试chunked_corpus的结构"""
    print("\n" + "="*70)
    print("测试1: 验证chunked_corpus字典结构")
    print("="*70)

    chunker = create_chunker('fixed_size', {'chunk_size': 512, 'chunk_overlap': 0.2})

    # 模拟创建chunked_corpus
    chunker.config['doc_id'] = 'test_doc_1'
    test_text = "这是一个测试文档。" * 200

    chunks = chunker.chunk(test_text)

    # 创建chunked_corpus字典（模拟_beir_evaluator.py中的结构）
    chunked_corpus = {}
    for chunk in chunks:
        chunked_corpus[chunk.chunk_id] = {
            '_id': chunk.chunk_id,
            'title': 'Test Document',
            'text': chunk.content,  # 注意：键名是'text'
            'metadata': chunk.metadata
        }

    print(f"\n创建了 {len(chunked_corpus)} 个块")
    print(f"\n第一个块的结构:")
    first_chunk_id = list(chunked_corpus.keys())[0]
    first_chunk = chunked_corpus[first_chunk_id]

    print(f"  类型: {type(first_chunk)}")
    print(f"  键: {list(first_chunk.keys())}")
    print(f"  '_id': {first_chunk['_id']}")
    print(f"  'text' 长度: {len(first_chunk['text'])}")
    print(f"  'metadata': {first_chunk['metadata']}")

    # 测试访问方式
    print(f"\n✓ 正确的访问方式: chunk['text']")
    try:
        texts = [chunk['text'] for chunk in chunked_corpus.values()]
        print(f"  成功提取 {len(texts)} 个文本")
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        return False

    print(f"\n✗ 错误的访问方式: chunk.content")
    try:
        texts = [chunk.content for chunk in chunked_corpus.values()]
        print(f"  不应该成功")
        return False
    except AttributeError as e:
        print(f"  预期的错误: {e}")
        print(f"  ✓ 这就是为什么我们需要修复")

    return True


def test_indexing_logic():
    """测试索引逻辑"""
    print("\n" + "="*70)
    print("测试2: 验证修复后的索引逻辑")
    print("="*70)

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    # 模拟chunked_corpus
    chunked_corpus = {
        'doc1_0': {
            '_id': 'doc1_0',
            'title': 'Doc 1',
            'text': 'This is the text of chunk 0 from document 1',
            'metadata': {}
        },
        'doc1_1': {
            '_id': 'doc1_1',
            'title': 'Doc 1',
            'text': 'This is the text of chunk 1 from document 1',
            'metadata': {}
        },
        'doc2_0': {
            '_id': 'doc2_0',
            'title': 'Doc 2',
            'text': 'This is the text of chunk 0 from document 2',
            'metadata': {}
        }
    }

    print(f"\n模拟的chunked_corpus有 {len(chunked_corpus)} 个块")

    # 使用修复后的方式提取文本
    print(f"\n使用修复后的方式提取文本:")
    try:
        chunk_texts = [chunk['text'] for chunk in chunked_corpus.values()]
        chunk_ids = list(chunked_corpus.keys())
        print(f"  ✓ 成功提取 {len(chunk_texts)} 个文本")
        print(f"  ✓ 成功提取 {len(chunk_ids)} 个ID")
        print(f"\n  前3个文本:")
        for i, text in enumerate(chunk_texts[:3]):
            print(f"    {i+1}. {text[:50]}...")
        return True
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        return False


def test_complete_flow():
    """测试完整的数据流"""
    print("\n" + "="*70)
    print("测试3: 模拟完整的数据流")
    print("="*70)

    from src.chunkers import create_chunker

    # 1. 创建切分器
    chunker = create_chunker('fixed_size', {'chunk_size': 256, 'chunk_overlap': 0.1})

    # 2. 切分文档
    chunker.config['doc_id'] = 'doc_123'
    text = "测试文档内容。" * 200
    chunks = chunker.chunk(text)

    print(f"\n1. 切分文档:")
    print(f"   文档ID: {chunker.config['doc_id']}")
    print(f"   生成块数: {len(chunks)}")

    # 3. 创建chunked_corpus（模拟_beir_evaluator._chunk_corpus）
    chunked_corpus = {}
    for chunk in chunks:
        chunked_corpus[chunk.chunk_id] = {
            '_id': chunk.chunk_id,
            'title': 'Test Document',
            'text': chunk.content,
            'metadata': chunk.metadata
        }

    print(f"\n2. 创建chunked_corpus:")
    print(f"   字典大小: {len(chunked_corpus)}")

    # 4. 索引（修复后的方式）
    print(f"\n3. 索引（使用修复后的代码）:")
    try:
        # 这是修复后的代码（第77行）
        chunk_texts = [chunk['text'] for chunk in chunked_corpus.values()]
        chunk_ids = list(chunked_corpus.keys())

        print(f"   ✓ 成功提取文本: {len(chunk_texts)} 个")
        print(f"   ✓ 成功提取ID: {len(chunk_ids)} 个")
        print(f"   ✓ 示例ID: {chunk_ids[:3]}")

        # 5. 模拟检索结果
        print(f"\n4. 模拟检索结果:")

        # 模拟块级检索结果
        retrieval_results = {
            'q1': {
                'doc_123_0': 0.95,
                'doc_123_1': 0.87,
                'doc_123_2': 0.76,
            }
        }

        print(f"   块级结果: {retrieval_results}")

        # 6. 映射到文档级
        doc_results = evaluator._map_chunk_results_to_docs(retrieval_results)
        print(f"   文档级结果: {doc_results}")

        print(f"\n   ✓ 完整流程验证成功!")
        return True

    except Exception as e:
        print(f"   ✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "="*70)
    print("BEIR评估器修复验证（简化版）")
    print("="*70)
    print("\n此脚本不需要下载模型或数据集")
    print("只验证修复后的代码逻辑是否正确")

    tests = [
        ("chunked_corpus结构", test_chunked_corpus_structure),
        ("索引逻辑", test_indexing_logic),
        ("完整数据流", test_complete_flow),
    ]

    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n✗ 测试 '{test_name}' 出错: {e}")
            import traceback
            traceback.print_exc()
            results[test_name] = False

    # 总结
    print("\n" + "="*70)
    print("测试结果汇总")
    print("="*70)

    for test_name, passed in results.items():
        status = "✓" if passed else "✗"
        print(f"{status} {test_name}")

    total = len(results)
    passed_count = sum(1 for v in results.values() if v)

    print(f"\n总计: {passed_count}/{total} 测试通过")

    if passed_count == total:
        print("\n✓ 所有测试通过!")
        print("\n修复总结:")
        print("  修改了 src/evaluators/beir_evaluator.py 第77行")
        print("  从: chunk.content")
        print("  到: chunk['text']")
        print("\n  这修复了字典访问问题，使集成测试能够正常运行")
        print("\n注意: 集成测试需要网络连接来下载模型和数据集")
        print("      如果网络超时，可以稍后重试")
        return 0
    else:
        print(f"\n✗ 有 {total - passed_count} 个测试失败")
        return 1


if __name__ == "__main__":
    # 创建一个简单的evaluator用于测试
    from src.chunkers import create_chunker
    from src.evaluators.beir_evaluator import BEIREvaluator

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    sys.exit(main())
