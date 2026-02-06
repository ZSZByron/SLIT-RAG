#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
实验脚本：BEIR数据集评价示例
需要安装完整依赖后运行
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def check_dependencies():
    """检查依赖是否已安装"""
    missing_deps = []
    
    try:
        import beir
    except ImportError:
        missing_deps.append("beir")
    
    try:
        import sentence_transformers
    except ImportError:
        missing_deps.append("sentence-transformers")
    
    try:
        import rank_bm25
    except ImportError:
        missing_deps.append("rank-bm25")
    
    if missing_deps:
        print("❌ 缺少以下依赖:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\n请安装: pip install beir sentence-transformers rank-bm25")
        return False
    
    print("✅ 所有依赖已安装")
    return True


def run_beir_evaluation():
    """运行BEIR评价示例"""
    from src.chunkers import create_chunker
    from src.evaluators import BEIREvaluator
    from sentence_transformers import SentenceTransformer
    import time
    
    print("\n" + "="*60)
    print("BEIR数据集评价示例")
    print("="*60)
    
    # 1. 创建切分器
    print("\n1. 创建切分器...")
    chunker = create_chunker('fixed_size', {
        'chunk_size': 512,
        'chunk_overlap': 0.2
    })
    print(f"   切分器: {chunker.__class__.__name__}")
    print(f"   配置: chunk_size=512, overlap=0.2")
    
    # 2. 创建嵌入模型
    print("\n2. 加载嵌入模型...")
    print("   模型: all-MiniLM-L6-v2")
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # 3. 创建评价器
    print("\n3. 创建评价器...")
    evaluator = BEIREvaluator(
        chunker=chunker,
        embedding_model=embedding_model,
        alpha=0.5
    )
    print("   alpha=0.5 (50% BM25 + 50% Cosine)")
    
    # 4. 选择数据集
    datasets_to_test = ['scifact']  # 使用最小数据集快速测试
    
    for dataset_name in datasets_to_test:
        print(f"\n{'='*60}")
        print(f"评价数据集: {dataset_name}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        try:
            # 5. 运行评价
            results = evaluator.evaluate_dataset(dataset_name)
            
            # 6. 打印结果
            evaluator.print_results(dataset_name)
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"\n⏱️  评价耗时: {duration:.1f} 秒")
            
            # 7. 保存结果
            results_file = f"results_{dataset_name}.json"
            import json
            
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            print(f"📄 结果已保存到: {results_file}")
            
        except Exception as e:
            print(f"❌ 评价 {dataset_name} 时出错: {e}")
            import traceback
            traceback.print_exc()


def run_comparison():
    """运行多种切分器对比"""
    from src.chunkers import create_chunker
    from src.evaluators import BEIREvaluator
    from sentence_transformers import SentenceTransformer
    import json
    
    print("\n" + "="*60)
    print("多种切分器对比示例")
    print("="*60)
    
    # 定义要对比的切分器
    chunker_configs = {
        'fixed_size_256': {
            'chunker_type': 'fixed_size',
            'config': {'chunk_size': 256, 'chunk_overlap': 0.1}
        },
        'fixed_size_512': {
            'chunker_type': 'fixed_size',
            'config': {'chunk_size': 512, 'chunk_overlap': 0.1}
        },
        'recursive': {
            'chunker_type': 'recursive',
            'config': {'chunk_size': 512, 'chunk_overlap': 0.2}
        },
        'sentence': {
            'chunker_type': 'sentence',
            'config': {'max_sentences': 3, 'min_sentences': 1}
        }
    }
    
    # 加载嵌入模型
    print("\n加载嵌入模型...")
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # 运行对比
    dataset_name = 'scifact'
    all_results = {}
    
    for name, config_data in chunker_configs.items():
        print(f"\n--- 测试 {name} ---")
        
        # 创建切分器
        chunker = create_chunker(config_data['chunker_type'], config_data['config'])
        
        # 创建评价器
        evaluator = BEIREvaluator(
            chunker=chunker,
            embedding_model=embedding_model,
            alpha=0.5
        )
        
        # 运行评价
        try:
            results = evaluator.evaluate_dataset(dataset_name)
            all_results[name] = results
            
            # 提取关键指标
            ndcg10 = results['ndcg']['NDCG@10']
            recall10 = results['recall']['Recall@10']
            print(f"NDCG@10: {ndcg10:.4f}, Recall@10: {recall10:.4f}")
            
        except Exception as e:
            print(f"❌ 评价 {name} 时出错: {e}")
    
    # 保存对比结果
    print(f"\n保存对比结果...")
    with open(f"comparison_{dataset_name}.json", 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    # 打印对比表格
    print(f"\n{'='*60}")
    print("对比结果汇总")
    print(f"{'='*60}")
    print(f"{'切分器':<20} {'NDCG@10':<10} {'Recall@10':<10} {'块数':<10}")
    print("-"*60)
    
    for name, results in all_results.items():
        ndcg10 = results['ndcg']['NDCG@10']
        recall10 = results['recall']['Recall@10']
        num_chunks = results['chunk_stats']['num_chunks']
        
        print(f"{name:<20} {ndcg10:<10.4f} {recall10:<10.4f} {num_chunks:<10}")


def main():
    """主函数"""
    print("\n" + "="*60)
    print("文本切分验证系统 - BEIR评价实验")
    print("="*60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n请先安装缺失的依赖，然后重新运行此脚本。")
        return
    
    # 选择运行模式
    print("\n请选择运行模式:")
    print("1. 单个数据集评价（快速）")
    print("2. 多切分器对比（较慢）")
    print("3. 两者都运行")
    
    choice = input("\n请输入选择 (1/2/3): ").strip()
    
    if choice == "1":
        run_beir_evaluation()
    elif choice == "2":
        run_comparison()
    elif choice == "3":
        print("\n先运行单个数据集评价...")
        run_beir_evaluation()
        print("\n再运行多种切分器对比...")
        run_comparison()
    else:
        print("无效选择，退出程序。")
        return
    
    print("\n" + "="*60)
    print("实验完成！")
    print("="*60)
    
    print("\n查看结果:")
    print("- results_*.json: 单个数据集结果")
    print("- comparison_*.json: 切分器对比结果")


if __name__ == "__main__":
    main()
