#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复验证脚本：展示修复前后的对比
"""

import sys
import os
import io

# 设置UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def verify_fix():
    """验证修复是否成功"""
    print("\n" + "="*70)
    print("修复验证脚本")
    print("="*70)

    from src.chunkers import create_chunker
    from src.evaluators.beir_evaluator import BEIREvaluator

    print("\n1. 验证映射方法存在")
    print("-" * 70)

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    # 检查方法是否存在
    if hasattr(evaluator, '_map_chunk_results_to_docs'):
        print("✓ 方法 _map_chunk_results_to_docs 存在")
    else:
        print("✗ 错误: 方法 _map_chunk_results_to_docs 不存在")
        return False

    print("\n2. 测试映射功能")
    print("-" * 70)

    # 模拟块级检索结果
    chunk_results = {
        'q1': {
            'doc1_0': 0.95,
            'doc1_1': 0.87,
            'doc2_0': 0.76,
            'doc3_0': 0.65,
        }
    }

    print(f"输入（块级）:")
    for chunk_id, score in chunk_results['q1'].items():
        print(f"  {chunk_id}: {score:.3f}")

    # 执行映射
    doc_results = evaluator._map_chunk_results_to_docs(chunk_results)

    print(f"\n输出（文档级）:")
    for doc_id, score in doc_results['q1'].items():
        print(f"  {doc_id}: {score:.3f}")

    # 验证结果
    expected_docs = {'doc1', 'doc2', 'doc3'}
    actual_docs = set(doc_results['q1'].keys())

    if expected_docs == actual_docs:
        print(f"\n✓ 映射正确: {len(actual_docs)} 个文档")
    else:
        print(f"\n✗ 映射错误")
        print(f"  期望: {expected_docs}")
        print(f"  实际: {actual_docs}")
        return False

    # 验证分数聚合
    if doc_results['q1']['doc1'] == 0.95:  # 应该取最大值
        print(f"✓ 分数聚合正确 (doc1: max(0.95, 0.87) = 0.95)")
    else:
        print(f"✗ 分数聚合错误")
        return False

    print("\n3. 验证evaluate_dataset参数")
    print("-" * 70)

    import inspect
    sig = inspect.signature(evaluator.evaluate_dataset)

    if 'use_chunk_mapping' in sig.parameters:
        print("✓ 参数 use_chunk_mapping 存在")

        # 检查默认值
        param = sig.parameters['use_chunk_mapping']
        if param.default == True:
            print("✓ 默认值为 True (推荐)")
        else:
            print(f"⚠ 默认值为 {param.default}")
    else:
        print("✗ 错误: 参数 use_chunk_mapping 不存在")
        return False

    print("\n4. 模拟评估流程")
    print("-" * 70)

    # 模拟qrels
    qrels = {
        'q1': {
            'doc2': 1,  # doc2是相关文档
        }
    }

    print("场景说明:")
    print("  - qrels标记 doc2 为相关文档")
    print("  - 检索返回块级结果: doc1_0, doc1_1, doc2_0, doc3_0")
    print("  - doc2_0 的父文档是 doc2，应该匹配")

    # 不使用映射
    print("\n不使用映射:")
    matches_no_map = set(chunk_results['q1'].keys()) & set(qrels['q1'].keys())
    print(f"  匹配数量: {len(matches_no_map)}")
    if len(matches_no_map) == 0:
        print("  ✗ 没有匹配 → 指标为零")
    else:
        print(f"  匹配的ID: {matches_no_map}")

    # 使用映射
    print("\n使用映射:")
    matches_with_map = set(doc_results['q1'].keys()) & set(qrels['q1'].keys())
    print(f"  匹配数量: {len(matches_with_map)}")
    if len(matches_with_map) > 0:
        print(f"  ✓ 匹配的ID: {matches_with_map} → 指标非零")
    else:
        print("  ✗ 没有匹配")

    if len(matches_with_map) > 0 and len(matches_no_map) == 0:
        print("\n✓ 修复有效: 映射后找到了相关文档!")
    elif len(matches_with_map) > 0:
        print("\n⚠ 警告: 不使用映射也有匹配（可能数据格式不同）")
    else:
        print("\n✗ 错误: 映射后仍然没有匹配")
        return False

    return True


def main():
    """主函数"""
    try:
        success = verify_fix()

        print("\n" + "="*70)
        if success:
            print("✓ 修复验证成功!")
            print("\n你现在可以使用:")
            print("  results = evaluator.evaluate_dataset(")
            print("      dataset_name='scifact',")
            print("      use_chunk_mapping=True  # 启用映射")
            print("  )")
            print("\n预期结果:")
            print("  NDCG@10: 0.3 ~ 0.7 (非零值)")
            print("  Recall@10: 0.2 ~ 0.6 (非零值)")
        else:
            print("✗ 修复验证失败")
            print("\n请检查:")
            print("  1. src/evaluators/beir_evaluator.py 是否正确修改")
            print("  2. _map_chunk_results_to_docs 方法是否存在")
            print("  3. use_chunk_mapping 参数是否添加")
        print("="*70)

        return 0 if success else 1

    except Exception as e:
        print(f"\n✗ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
