#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试运行器：运行所有测试套件
"""

import sys
import os
import subprocess
from pathlib import Path

# 获取test目录路径
test_dir = Path(__file__).parent

# 定义测试套件
TEST_SUITES = {
    '单元测试': 'test_chunk_to_doc_mapping.py',
    '集成测试': 'test_beir_evaluation.py',
}


def run_test_suite(test_name, test_file):
    """运行单个测试套件"""
    print("\n" + "="*80)
    print(f"运行测试套件: {test_name}")
    print("="*80)

    test_path = test_dir / test_file

    if not test_path.exists():
        print(f"❌ 错误: 测试文件不存在: {test_path}")
        return False

    try:
        result = subprocess.run(
            [sys.executable, str(test_path)],
            cwd=test_dir.parent,
            capture_output=False,
            text=True
        )

        return result.returncode == 0

    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "="*80)
    print("文本切分验证系统 - 测试运行器")
    print("="*80)

    print("\n可用的测试套件:")
    for idx, (name, _) in enumerate(TEST_SUITES.items(), 1):
        print(f"  {idx}. {name}")
    print(f"  {len(TEST_SUITES) + 1}. 运行所有测试")
    print(f"  0. 退出")

    try:
        choice = input("\n请选择要运行的测试 (0-{}): ".format(len(TEST_SUITES) + 1)).strip()
        choice = int(choice)

        if choice == 0:
            print("\n退出测试运行器")
            return 0

        results = {}

        if choice == len(TEST_SUITES) + 1:
            # 运行所有测试
            print("\n将运行所有测试套件...\n")
            for test_name, test_file in TEST_SUITES.items():
                results[test_name] = run_test_suite(test_name, test_file)

        elif 1 <= choice <= len(TEST_SUITES):
            # 运行选中的测试
            test_name = list(TEST_SUITES.keys())[choice - 1]
            test_file = TEST_SUITES[test_name]
            results[test_name] = run_test_suite(test_name, test_file)

        else:
            print("❌ 无效的选择")
            return 1

        # 打印汇总
        print("\n" + "="*80)
        print("测试结果汇总")
        print("="*80)

        for test_name, passed in results.items():
            status = "✅ 通过" if passed else "❌ 失败"
            print(f"{status}: {test_name}")

        total = len(results)
        passed_count = sum(1 for v in results.values() if v)

        print(f"\n总计: {passed_count}/{total} 测试套件通过")

        if passed_count == total:
            print("\n🎉 所有测试通过!")
            return 0
        else:
            print(f"\n⚠️  有 {total - passed_count} 个测试套件失败")
            return 1

    except ValueError:
        print("❌ 无效的输入")
        return 1
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        return 1
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
