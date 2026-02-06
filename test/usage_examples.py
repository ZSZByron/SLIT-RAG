#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速使用示例：使用修复后的BEIR评估系统

此示例展示如何使用修复后的评估系统，获得正确的评估指标
"""

import sys
import os
import json
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class NumpyEncoder(json.JSONEncoder):
    """自定义JSON编码器，处理numpy数据类型"""
    def default(self, obj):
        if isinstance(obj, (np.integer, np.int64, np.int32)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


def example_basic_usage():
    """基本使用示例"""
    print("\n" + "="*60)
    print("示例1: 基本使用（推荐方式）")
    print("="*60)

    code = '''
from src.chunkers import create_chunker
from src.evaluators import BEIREvaluator
from sentence_transformers import SentenceTransformer

# 1. 创建切分器
chunker = create_chunker('fixed_size', {
    'chunk_size': 512,
    'chunk_overlap': 0.2
})

# 2. 加载嵌入模型
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# 3. 创建评价器
evaluator = BEIREvaluator(
    chunker=chunker,
    embedding_model=embedding_model,
    alpha=0.5  # BM25和向量的混合比例
)

# 4. 运行评估（启用块到文档映射）
results = evaluator.evaluate_dataset(
    dataset_name='scifact',
    top_k=10,
    use_chunk_mapping=True  # 这是关键！
)

# 5. 查看结果
print(f"NDCG@10: {results['ndcg']['NDCG@10']:.4f}")
print(f"Recall@10: {results['recall']['Recall@10']:.4f}")
'''

    print("\nPython代码:")
    print(code)


def example_comparison():
    """对比示例"""
    print("\n" + "="*60)
    print("示例2: 对比有/无映射的结果")
    print("="*60)

    code = '''
# 不使用映射（会得到零分）
results_no_map = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=False  # 禁用映射
)

# 使用映射（会得到正确分数）
results_with_map = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=True  # 启用映射
)

# 对比结果
print("无映射:", results_no_map['ndcg']['NDCG@10'])
print("有映射:", results_with_map['ndcg']['NDCG@10'])
'''

    print("\nPython代码:")
    print(code)


def example_save_results():
    """保存结果示例"""
    print("\n" + "="*60)
    print("示例3: 保存结果到文件")
    print("="*60)

    code = '''
import json

# 运行评估
results = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=True
)

# 保存到JSON文件
output_file = 'my_evaluation_results.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"结果已保存到: {output_file}")
'''

    print("\nPython代码:")
    print(code)


def example_custom_chunker():
    """自定义切分器示例"""
    print("\n" + "="*60)
    print("示例4: 使用不同的切分器")
    print("="*60)

    code = '''
# 递归切分器
chunker_recursive = create_chunker('recursive', {
    'chunk_size': 512,
    'chunk_overlap': 0.2
})

# 句子切分器
chunker_sentence = create_chunker('sentence', {
    'max_sentences': 3,
    'min_sentences': 1
})

# 使用不同的切分器
evaluator = BEIREvaluator(
    chunker=chunker_sentence,
    embedding_model=embedding_model,
    alpha=0.5
)

results = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=True
)
'''

    print("\nPython代码:")
    print(code)


def main():
    """主函数"""
    print("\n" + "="*60)
    print("BEIR评估系统 - 快速使用示例")
    print("="*60)

    print("\n这些示例展示如何使用修复后的评估系统")

    example_basic_usage()
    example_comparison()
    example_save_results()
    example_custom_chunker()

    print("\n" + "="*60)
    print("关键点")
    print("="*60)

    print("""
1. 始终使用 use_chunk_mapping=True
   这是解决零分问题的关键

2. 结果指标示例（正常范围）
   - NDCG@10: 0.3 ~ 0.7
   - Recall@10: 0.2 ~ 0.6
   - MAP@10: 0.2 ~ 0.5

3. 如果指标仍然是零
   - 检查数据集是否正确加载
   - 检查切分器是否正常工作
   - 运行诊断工具: python test/diagnose_zero_scores.py

4. 支持的数据集
   - scifact (小型，快速测试)
   - trec-covid (中型)
   - nfcorpus (中型)
   - 其他BEIR数据集
    """)


if __name__ == "__main__":
    main()
