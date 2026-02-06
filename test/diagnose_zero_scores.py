#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速诊断脚本：检查评估结果为零的问题

此脚本帮助诊断为什么BEIR评估结果全是零
"""

import sys
import os
import io

# 设置标准输出为UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker


def diagnose_chunk_id_format():
    """诊断块ID格式"""
    print("\n" + "="*60)
    print("诊断1: 检查块ID格式")
    print("="*60)

    # 创建切分器
    chunker = create_chunker('fixed_size', {
        'chunk_size': 512,
        'chunk_overlap': 0.2
    })

    # 设置文档ID并切分
    chunker.config['doc_id'] = 'test_doc_123'
    test_text = "这是一个测试文档。" * 200  # 创建足够长的文本

    chunks = chunker.chunk(test_text)

    print(f"\n文档ID: {chunker.config['doc_id']}")
    print(f"生成的块数量: {len(chunks)}")
    print(f"\n前5个块的ID:")

    for i, chunk in enumerate(chunks[:5]):
        print(f"  {i+1}. {chunk.chunk_id}")

    # 分析ID格式
    if chunks:
        first_chunk_id = chunks[0].chunk_id
        parts = first_chunk_id.rsplit('_', 1)

        print(f"\nID格式分析:")
        print(f"  完整ID: {first_chunk_id}")
        print(f"  分割结果: {parts}")

        if len(parts) == 2:
            doc_id, chunk_idx = parts
            print(f"  提取的文档ID: {doc_id}")
            print(f"  提取的块索引: {chunk_idx}")

            # 验证是否正确
            if doc_id == chunker.config['doc_id']:
                print(f"\n✓ ID格式正确，可以提取原始文档ID")
                return True
            else:
                print(f"\n✗ 警告: 提取的文档ID与原始ID不匹配")
                return False
        else:
            print(f"\n✗ 警告: ID格式不符合预期")
            return False


def simulate_retrieval_scenario():
    """模拟检索场景"""
    print("\n" + "="*60)
    print("诊断2: 模拟检索和评估场景")
    print("="*60)

    # 模拟场景
    print("\n场景说明:")
    print("  1. 文档库包含3个文档: doc1, doc2, doc3")
    print("  2. 每个文档被切分为2-3个块")
    print("  3. BEIR的qrels标记doc2与查询相关")
    print("  4. 检索系统返回块级结果")

    # 模拟块级检索结果
    chunk_results = {
        'q1': {
            'doc1_0': 0.95,
            'doc1_1': 0.87,
            'doc2_0': 0.76,  # 这个块的父文档是相关的
            'doc2_1': 0.82,  # 这个块的父文档是相关的
            'doc3_0': 0.65,
        }
    }

    # 模拟qrels（文档级）
    qrels = {
        'q1': {
            'doc2': 1,  # doc2是相关的
        }
    }

    print(f"\n块级检索结果:")
    for chunk_id, score in chunk_results['q1'].items():
        print(f"  {chunk_id}: {score:.3f}")

    print(f"\n文档级相关性判断 (qrels):")
    for doc_id, score in qrels['q1'].items():
        print(f"  {doc_id}: {score}")

    # 问题诊断
    print(f"\n问题诊断:")
    print(f"  检索结果中的ID: {list(chunk_results['q1'].keys())}")
    print(f"  qrels中的ID: {list(qrels['q1'].keys())}")

    common_ids = set(chunk_results['q1'].keys()) & set(qrels['q1'].keys())
    print(f"  匹配的ID数量: {len(common_ids)}")

    if len(common_ids) == 0:
        print(f"\n✗ 问题确认: 没有ID匹配，导致所有指标为零")
        print(f"  这就是为什么你的评估结果全是零!")
    else:
        print(f"\n✓ 有ID匹配")

    # 展示解决方案
    print(f"\n解决方案: 将块级结果映射到文档级")
    from src.evaluators.beir_evaluator import BEIREvaluator

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    doc_results = evaluator._map_chunk_results_to_docs(chunk_results)

    print(f"\n映射后的文档级结果:")
    for doc_id, score in doc_results['q1'].items():
        print(f"  {doc_id}: {score:.3f}")

    # 检查匹配
    common_ids_after = set(doc_results['q1'].keys()) & set(qrels['q1'].keys())
    print(f"\n  映射后匹配的ID数量: {len(common_ids_after)}")
    print(f"  匹配的ID: {common_ids_after}")

    if 'doc2' in common_ids_after:
        print(f"\n✓ 解决方案有效: doc2现在可以匹配了!")
        print(f"  评估指标将不再是零")
        return True
    else:
        print(f"\n✗ 映射后仍有问题")
        return False


def check_previous_results():
    """检查之前的结果文件"""
    print("\n" + "="*60)
    print("诊断3: 检查之前的结果文件")
    print("="*60)

    import json
    result_file = '../experiments/chunked_data/fixed_size_size512_overlap0.2_results.json'

    try:
        with open(result_file, 'r', encoding='utf-8') as f:
            results = json.load(f)

        print(f"\n找到结果文件: {result_file}")
        print(f"\n配置信息:")
        for key, value in results.get('config', {}).items():
            print(f"  {key}: {value}")

        print(f"\n评估指标:")
        all_zero = True
        for metric_type, metrics in results.get('metrics', {}).items():
            print(f"\n  {metric_type.upper()}:")
            for metric_name, value in metrics.items():
                print(f"    {metric_name}: {value}")
                if value > 0:
                    all_zero = False

        if all_zero:
            print(f"\n✗ 确认: 所有指标确实为零")
            print(f"  这证实了我们的诊断")
        else:
            print(f"\n✓ 某些指标非零")

        return True

    except FileNotFoundError:
        print(f"\n未找到结果文件: {result_file}")
        return False
    except Exception as e:
        print(f"\n读取文件时出错: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("BEIR评估结果为零 - 快速诊断工具")
    print("="*60)

    results = []

    # 运行诊断
    results.append(("块ID格式检查", diagnose_chunk_id_format()))
    results.append(("检索场景模拟", simulate_retrieval_scenario()))
    results.append(("之前结果检查", check_previous_results()))

    # 总结
    print("\n" + "="*60)
    print("诊断总结")
    print("="*60)

    for test_name, passed in results:
        status = "✓" if passed else "✗"
        print(f"{status} {test_name}")

    print("\n" + "="*60)
    print("结论")
    print("="*60)

    print("""
问题根源:
  你的评估系统使用了块级检索（chunk-level retrieval），
  但BEIR的qrels是文档级别的（document-level）。

  块ID格式: "doc123_0", "doc123_1", ...
  文档ID格式: "doc123"

  由于ID不匹配，评估器找不到相关文档，导致所有指标为零。

解决方案:
  已在BEIREvaluator中添加了块到文档映射功能。

  使用方法:
    evaluator.evaluate_dataset(
        dataset_name='scifact',
        use_chunk_mapping=True  # 启用映射
    )

  映射逻辑:
    - 从块ID提取文档ID: "doc123_0" -> "doc123"
    - 聚合同一文档所有块的分数（取最大值）
    - 使用文档级结果进行评估

验证:
  运行单元测试确认映射功能正常:
    python test/test_chunk_to_doc_mapping.py

  运行集成测试查看完整评估流程:
    python test/test_beir_evaluation.py
    """)


if __name__ == "__main__":
    main()
