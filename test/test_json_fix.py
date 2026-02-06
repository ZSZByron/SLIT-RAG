#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速测试JSON序列化修复
"""

import sys
import os
import io
import json
import numpy as np

# 设置UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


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


def test_numpy_encoding():
    """测试numpy类型序列化"""
    print("\n" + "="*60)
    print("测试: numpy类型JSON序列化")
    print("="*60)

    # 模拟BEIR评估结果（包含numpy类型）
    test_results = {
        'ndcg': {
            'NDCG@1': np.float64(0.4500),
            'NDCG@10': np.float64(0.5725),
        },
        'recall': {
            'Recall@1': np.int64(0),
            'Recall@10': np.int32(1),
        },
        'precision': {
            'P@10': np.float32(0.0770),
        },
        'chunk_stats': {
            'num_chunks': np.int64(33459),
            'avg_length': np.float64(512.5),
            'std_length': np.float64(50.2),
        }
    }

    print("\n1. 测试标准json.dump（应该失败）:")
    try:
        json_str = json.dumps(test_results)
        print("   ✗ 不应该成功")
        return False
    except TypeError as e:
        print(f"   ✓ 预期错误: {str(e)[:50]}...")

    print("\n2. 测试使用NumpyEncoder（应该成功）:")
    try:
        json_str = json.dumps(test_results, cls=NumpyEncoder, indent=2)
        print("   ✓ 序列化成功!")

        # 验证数据正确性
        data = json.loads(json_str)
        print(f"\n3. 验证数据:")
        print(f"   - NDCG@10: {data['ndcg']['NDCG@10']} (类型: {type(data['ndcg']['NDCG@10'])})")
        print(f"   - Recall@10: {data['recall']['Recall@10']} (类型: {type(data['recall']['Recall@10'])})")
        print(f"   - num_chunks: {data['chunk_stats']['num_chunks']} (类型: {type(data['chunk_stats']['num_chunks'])})")

        # 测试保存到文件
        test_file = os.path.join(os.path.dirname(__file__), 'test_json_output.json')
        with open(test_file, 'w', encoding='utf-8') as f:
            json.dump(test_results, f, indent=2, ensure_ascii=False, cls=NumpyEncoder)
        print(f"\n   ✓ 已保存到文件: {test_file}")

        # 读取并验证
        with open(test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        print(f"   ✓ 文件读取成功")

        # 清理测试文件
        os.remove(test_file)
        print(f"   ✓ 测试文件已清理")

        return True

    except Exception as e:
        print(f"   ✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("JSON序列化修复验证")
    print("="*60)

    success = test_numpy_encoding()

    print("\n" + "="*60)
    if success:
        print("✓ 修复验证成功!")
        print("\n修复说明:")
        print("  - 添加了 NumpyEncoder 类")
        print("  - 处理所有numpy数据类型（int32, float64, ndarray等）")
        print("  - 在json.dump时使用 cls=NumpyEncoder 参数")
        print("\n修改的文件:")
        print("  - test/test_beir_evaluation.py")
        print("  - test/usage_examples.py")
    else:
        print("✗ 修复验证失败")
    print("="*60)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
