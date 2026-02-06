#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
集成测试：测试完整的BEIR评估流程
"""

import sys
import os
import json
import io
import numpy as np

# 设置标准输出为UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker
from src.evaluators import BEIREvaluator
from sentence_transformers import SentenceTransformer


class NumpyEncoder(json.JSONEncoder):
    """自定义JSON编码器，处理numpy数据类型"""
    def default(self, obj):
        if isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif hasattr(obj, 'item'):  # 处理numpy标量
            return obj.item()
        return super().default(obj)


def test_full_evaluation_pipeline():
    """测试完整的评估流程（使用小型数据集）"""
    print("\n" + "="*60)
    print("集成测试1: 完整评估流程")
    print("="*60)

    try:
        # 1. 创建切分器
        print("\n1. 创建切分器...")
        chunker = create_chunker('fixed_size', {
            'chunk_size': 256,  # 使用较小的块以便更快
            'chunk_overlap': 0.1
        })
        print(f"   ✓ 切分器: {chunker.__class__.__name__}")

        # 2. 加载嵌入模型
        print("\n2. 加载嵌入模型...")
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print(f"   ✓ 模型: all-MiniLM-L6-v2")

        # 3. 创建评价器（启用块到文档映射）
        print("\n3. 创建评价器...")
        evaluator = BEIREvaluator(
            chunker=chunker,
            embedding_model=embedding_model,
            alpha=0.5
        )
        print(f"   ✓ 评价器创建成功")

        # 4. 运行评估（使用scifact数据集）
        print("\n4. 运行BEIR评估（scifact数据集）...")
        print("   注意: 这是完整流程测试，可能需要几分钟...")

        results = evaluator.evaluate_dataset(
            dataset_name='scifact',
            split='test',
            top_k=10,
            use_chunk_mapping=True  # 启用块到文档映射
        )

        # 5. 验证结果
        print("\n5. 验证结果...")

        # 检查是否有非零指标
        has_nonzero = False
        for metric_type in ['ndcg', 'map', 'recall', 'precision', 'mrr']:
            for metric_name, value in results[metric_type].items():
                if value > 0:
                    has_nonzero = True
                    print(f"   ✓ {metric_name}: {value:.4f}")
                    break

        if has_nonzero:
            print("\n✅ 测试通过: 评估返回了非零指标!")
            print(f"   - 块数量: {results['chunk_stats']['num_chunks']}")
            print(f"   - NDCG@10: {results['ndcg']['NDCG@10']:.4f}")
            print(f"   - Recall@10: {results['recall']['Recall@10']:.4f}")
            return True
        else:
            print("\n⚠️  警告: 所有指标仍为零")
            print("   这可能表示数据问题或映射未正确工作")
            return False

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_and_without_mapping():
    """对比有映射和无映射的结果"""
    print("\n" + "="*60)
    print("集成测试2: 对比有/无映射的评估结果")
    print("="*60)

    try:
        # 创建评估器
        chunker = create_chunker('fixed_size', {
            'chunk_size': 256,
            'chunk_overlap': 0.1
        })
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

        # 测试无映射（应该得到零分）
        print("\n1. 测试无映射...")
        evaluator_no_mapping = BEIREvaluator(
            chunker=chunker,
            embedding_model=embedding_model,
            alpha=0.5
        )

        results_no_mapping = evaluator_no_mapping.evaluate_dataset(
            dataset_name='scifact',
            split='test',
            top_k=10,
            use_chunk_mapping=False  # 禁用映射
        )

        # 测试有映射（应该得到非零分）
        print("\n2. 测试有映射...")
        evaluator_with_mapping = BEIREvaluator(
            chunker=chunker,
            embedding_model=embedding_model,
            alpha=0.5
        )

        results_with_mapping = evaluator_with_mapping.evaluate_dataset(
            dataset_name='scifact',
            split='test',
            top_k=10,
            use_chunk_mapping=True  # 启用映射
        )

        # 对比结果
        print("\n3. 对比结果:")
        print(f"{'指标':<15} {'无映射':<12} {'有映射':<12} {'改进':<10}")
        print("-" * 60)

        metrics_to_compare = [
            ('ndcg', 'NDCG@10'),
            ('recall', 'Recall@10'),
            ('precision', 'P@10'),
        ]

        improvements = []
        for metric_type, metric_name in metrics_to_compare:
            no_map = results_no_mapping[metric_type][metric_name]
            with_map = results_with_mapping[metric_type][metric_name]
            diff = with_map - no_map

            status = "✓" if diff > 0 else "✗"
            print(f"{status} {metric_name:<15} {no_map:<12.4f} {with_map:<12.4f} {diff:<10.4f}")
            improvements.append(diff)

        if all(diff > 0 for diff in improvements):
            print("\n✅ 测试通过: 映射功能显著改善了所有指标!")
            return True
        else:
            print("\n⚠️  警告: 某些指标没有改善")
            return False

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_debug_output():
    """测试调试输出"""
    print("\n" + "="*60)
    print("集成测试3: 调试输出和结果保存")
    print("="*60)

    try:
        # 创建评估器
        chunker = create_chunker('fixed_size', {
            'chunk_size': 256,
            'chunk_overlap': 0.1
        })
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        evaluator = BEIREvaluator(
            chunker=chunker,
            embedding_model=embedding_model,
            alpha=0.5
        )

        # 运行评估
        print("\n运行评估...")
        results = evaluator.evaluate_dataset(
            dataset_name='scifact',
            split='test',
            top_k=10,
            use_chunk_mapping=True
        )

        # 保存结果到test目录
        output_file = os.path.join(
            os.path.dirname(__file__),
            'test_evaluation_results.json'
        )

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False, cls=NumpyEncoder)

        print(f"\n✅ 测试通过: 结果已保存到 {output_file}")

        # 打印摘要
        print(f"\n结果摘要:")
        print(f"  数据集: {results['dataset']}")
        print(f"  切分器: {results['chunker']}")
        print(f"  块数量: {results['chunk_stats']['num_chunks']}")
        print(f"  平均块长度: {results['chunk_stats']['avg_length']:.1f}")
        print(f"\n  关键指标:")
        print(f"    NDCG@10: {results['ndcg']['NDCG@10']:.4f}")
        print(f"    Recall@10: {results['recall']['Recall@10']:.4f}")
        print(f"    MRR@10: {results['mrr']['MRR@10']:.4f}")

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_integration_tests():
    """运行所有集成测试"""
    print("\n" + "="*60)
    print("BEIR评估流程 - 集成测试套件")
    print("="*60)
    print("\n注意: 这些测试需要下载BEIR数据集，可能需要几分钟时间")

    tests = [
        ("完整评估流程", test_full_evaluation_pipeline),
        ("有/无映射对比", test_with_and_without_mapping),
        ("调试输出", test_debug_output),
    ]

    results = {}

    for test_name, test_func in tests:
        print(f"\n运行测试: {test_name}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ 测试 '{test_name}' 出错: {e}")
            results[test_name] = False

    # 汇总
    print("\n" + "="*60)
    print("集成测试结果汇总")
    print("="*60)

    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status}: {test_name}")

    total = len(results)
    passed = sum(1 for v in results.values() if v)

    print(f"\n总计: {passed}/{total} 测试通过")

    return passed == total


if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)
