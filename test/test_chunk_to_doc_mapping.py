#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
单元测试：测试块到文档映射功能
"""

import sys
import os
import io

# 设置标准输出为UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.evaluators.beir_evaluator import BEIREvaluator
from src.chunkers import create_chunker


def test_map_chunk_results_to_docs_basic():
    """测试基本的块到文档映射功能"""
    print("\n" + "="*60)
    print("测试1: 基本的块到文档映射")
    print("="*60)

    # 创建一个简单的评价器实例
    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    # 模拟块级检索结果
    chunk_results = {
        'query_1': {
            'doc123_0': 0.95,
            'doc123_1': 0.87,
            'doc456_0': 0.76,
            'doc789_0': 0.65,
            'doc789_1': 0.82,
        }
    }

    # 执行映射
    doc_results = evaluator._map_chunk_results_to_docs(chunk_results)

    # 验证结果
    assert 'query_1' in doc_results, "查询ID应该在结果中"
    assert 'doc123' in doc_results['query_1'], "文档ID应该被提取"
    assert 'doc456' in doc_results['query_1'], "单个块的文档应该存在"
    assert 'doc789' in doc_results['query_1'], "多块文档应该存在"

    # 验证分数聚合（应该取最大值）
    assert doc_results['query_1']['doc123'] == 0.95, f"doc123应该取最大值0.95，实际为{doc_results['query_1']['doc123']}"
    assert doc_results['query_1']['doc456'] == 0.76, f"doc456应该保持0.76，实际为{doc_results['query_1']['doc456']}"
    assert doc_results['query_1']['doc789'] == 0.82, f"doc789应该取最大值0.82，实际为{doc_results['query_1']['doc789']}"

    print("✅ 测试通过: 块到文档映射功能正常")
    print(f"   - 块级结果: {len(chunk_results['query_1'])} 个块")
    print(f"   - 文档级结果: {len(doc_results['query_1'])} 个文档")
    print(f"   - doc123分数: {doc_results['query_1']['doc123']} (来自2个块)")
    print(f"   - doc789分数: {doc_results['query_1']['doc789']} (来自2个块)")

    return True


def test_map_chunk_results_multiple_queries():
    """测试多个查询的映射"""
    print("\n" + "="*60)
    print("测试2: 多查询的块到文档映射")
    print("="*60)

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    # 多个查询的块级结果
    chunk_results = {
        'query_1': {
            'doc123_0': 0.95,
            'doc123_1': 0.87,
        },
        'query_2': {
            'doc456_0': 0.88,
            'doc789_0': 0.72,
        },
        'query_3': {
            'doc123_0': 0.65,
            'doc456_0': 0.91,
        }
    }

    doc_results = evaluator._map_chunk_results_to_docs(chunk_results)

    # 验证每个查询都被正确处理
    assert len(doc_results) == 3, "应该有3个查询"
    assert len(doc_results['query_1']) == 1, "query_1应该返回1个文档"
    assert len(doc_results['query_2']) == 2, "query_2应该返回2个文档"
    assert len(doc_results['query_3']) == 2, "query_3应该返回2个文档"

    print("✅ 测试通过: 多查询映射功能正常")
    for query_id in doc_results:
        print(f"   - {query_id}: {len(doc_results[query_id])} 个文档")

    return True


def test_map_chunk_results_edge_cases():
    """测试边界情况"""
    print("\n" + "="*60)
    print("测试3: 边界情况处理")
    print("="*60)

    chunker = create_chunker('fixed_size', {'chunk_size': 512})
    evaluator = BEIREvaluator(chunker=chunker, embedding_model=None, alpha=0.5)

    # 测试空结果
    empty_results = {}
    doc_results = evaluator._map_chunk_results_to_docs(empty_results)
    assert doc_results == {}, "空结果应该返回空字典"

    # 测试没有下划线的ID（不应该发生，但要健壮）
    edge_case = {
        'query_1': {
            'nodocid': 0.95,
            'doc123_0': 0.87,
        }
    }
    doc_results = evaluator._map_chunk_results_to_docs(edge_case)
    # nodocid会被当作整个文档ID
    assert 'nodocid' in doc_results['query_1'], "无下划线的ID应该被保留"

    print("✅ 测试通过: 边界情况处理正常")
    print("   - 空结果处理: 正常")
    print("   - 异常ID格式处理: 正常")

    return True


def test_chunk_id_extraction():
    """测试块ID提取逻辑"""
    print("\n" + "="*60)
    print("测试4: 块ID提取逻辑")
    print("="*60)

    # 测试各种ID格式
    test_cases = [
        ('doc123_0', 'doc123'),
        ('doc456_999', 'doc456'),
        ('mydoc_with_underscores_1', 'mydoc_with_underscores'),  # 注意：从右边分割
        ('simple_0', 'simple'),
    ]

    print("   测试ID提取:")
    for chunk_id, expected_doc_id in test_cases:
        extracted = chunk_id.rsplit('_', 1)[0]
        status = "✓" if extracted == expected_doc_id else "✗"
        print(f"   {status} {chunk_id} -> {extracted} (期望: {expected_doc_id})")
        assert extracted == expected_doc_id, f"ID提取失败: {chunk_id}"

    print("✅ 测试通过: 块ID提取逻辑正确")

    return True


def run_all_tests():
    """运行所有单元测试"""
    print("\n" + "="*60)
    print("块到文档映射功能 - 单元测试套件")
    print("="*60)

    tests = [
        test_map_chunk_results_to_docs_basic,
        test_map_chunk_results_multiple_queries,
        test_map_chunk_results_edge_cases,
        test_chunk_id_extraction,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ 测试失败: {test.__name__}")
            print(f"   错误: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "="*60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("="*60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
