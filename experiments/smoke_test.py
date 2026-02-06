#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
阶段1：烟雾测试（Smoke Test）
目标：验证DashScope API集成和流程跑通
数据集：SciFact（BEIR最小数据集）
配置：2个参数组合
"""

import sys
import os
import json
import time
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chunkers import create_chunker
from src.embeddings import create_embedding_model
from src.evaluators import BEIREvaluator
from src.utils.mlflow_tracker import ExperimentTracker

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="烟雾测试 - 验证基本功能")
    parser.add_argument("--config", default="config/smoke_test_config.yaml", help="配置文件路径")
    parser.add_argument("--output", default="results/smoke_test", help="输出目录")
    parser.add_argument("--mlflow-uri", default="./mlflow_runs", help="MLflow跟踪URI")
    parser.add_argument("--track", action="store_true", help="启用MLflow跟踪")
    parser.add_argument("--model", default="qwen3-embedding-4b", help="DashScope模型名称")
    return parser.parse_args()

def load_config(config_path: str):
    """加载配置文件"""
    if not os.path.exists(config_path):
        # 如果配置文件不存在，使用默认配置
        default_config = {
            "test_configs": [
                {
                    "name": "Config-A",
                    "chunker_type": "fixed_size",
                    "chunker_params": {"chunk_size": 512, "chunk_overlap": 0.2}
                },
                {
                    "name": "Config-B", 
                    "chunker_type": "fixed_size",
                    "chunker_params": {"chunk_size": 256, "chunk_overlap": 0.1}
                }
            ],
            "embedding_model": "qwen3-embedding-4b",
            "alpha": 0.5,
            "dataset": "scifact"
        }
        
        # 保存默认配置
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        print(f"创建默认配置文件: {config_path}")
        return default_config
    
    with open(config_path, 'r') as f:
        return json.load(f)

def run_single_experiment(config_data: dict, embedding_model, dataset: str, tracker: ExperimentTracker = None) -> dict:
    """运行单个实验"""
    print(f"\n{'='*50}")
    print(f"运行实验: {config_data['name']}")
    print(f"{'='*50}")
    
    # 1. 创建切分器
    chunker = create_chunker(config_data['chunker_type'], config_data['chunker_params'])
    print(f"切分器: {chunker.__class__.__name__}")
    print(f"参数: {config_data['chunker_params']}")
    
    # 2. 创建评价器
    evaluator = BEIREvaluator(
        chunker=chunker,
        embedding_model=embedding_model,
        alpha=config_data.get('alpha', 0.5)
    )
    
    # 3. 运行评价
    start_time = time.time()
    try:
        results = evaluator.evaluate_dataset(dataset)
        end_time = time.time()
        duration = end_time - start_time
        
        # 提取关键指标
        metrics = {
            'ndcg_at_10': results['ndcg']['NDCG@10'],
            'recall_at_10': results['recall']['Recall@10'],
            'precision_at_10': results['precision']['Precision@10'],
            'map_score': results['map']['MAP'],
            'mrr': results['mrr']['mrr'],
            'duration_seconds': duration,
            'num_chunks': results['chunk_stats']['num_chunks']
        }
        
        print(f"\n实验结果:")
        print(f"NDCG@10: {metrics['ndcg_at_10']:.4f}")
        print(f"Recall@10: {metrics['recall_at_10']:.4f}")
        print(f"块数: {metrics['num_chunks']}")
        print(f"耗时: {duration:.1f}秒")
        
        # 记录到MLflow
        if tracker:
            experiment_config = {
                'config_id': config_data['name'],
                'chunker_type': config_data['chunker_type'],
                **config_data['chunker_params'],
                'alpha': config_data.get('alpha', 0.5),
                'dataset': dataset,
                'embedding_model': embedding_model.model_name
            }
            
            tracker.log_experiment(
                config=experiment_config,
                metrics=metrics,
                tags={'phase': 'smoke_test'},
                run_name=config_data['name']
            )
        
        return {
            'config': config_data,
            'metrics': metrics,
            'success': True
        }
        
    except Exception as e:
        print(f"实验失败: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            'config': config_data,
            'error': str(e),
            'success': False
        }

def main():
    """主函数"""
    args = parse_arguments()
    
    print("\n" + "="*60)
    print("阶段1：烟雾测试（Smoke Test）")
    print("目标：验证DashScope API集成和基本流程")
    print("="*60)
    
    # 加载配置
    config = load_config(args.config)
    
    # 创建输出目录
    output_dir = Path(args.output) / datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"输出目录: {output_dir}")
    
    # 初始化MLflow
    tracker = None
    if args.track:
        tracker = ExperimentTracker(tracking_uri=args.mlflow_uri)
        print(f"MLflow跟踪启用: {args.mlflow_uri}")
    
    # 创建嵌入模型
    print(f"\n创建DashScope嵌入模型: {args.model}")
    try:
        embedding_model = create_embedding_model('dashscope', model_name=args.model)
        print(f"嵌入模型: {embedding_model}")
        print(f"向量维度: {embedding_model.get_dimension()}")
        print(f"批处理大小: {embedding_model.batch_size}")
    except Exception as e:
        print(f"创建嵌入模型失败: {e}")
        print("请检查DashScope API密钥配置")
        return
    
    # 运行实验
    all_results = []
    test_configs = config['test_configs']
    dataset = config.get('dataset', 'scifact')
    alpha = config.get('alpha', 0.5)
    
    print(f"\n将在 {dataset} 数据集上测试 {len(test_configs)} 个配置")
    print(f"使用嵌入模型: {args.model}")
    print(f"Alpha (BM25权重): {alpha}")
    
    for i, test_config in enumerate(test_configs, 1):
        print(f"\n进度: {i}/{len(test_configs)}")
        result = run_single_experiment(
            test_config, 
            embedding_model, 
            dataset,
            tracker
        )
        all_results.append(result)
    
    # 保存结果
    results_file = output_dir / "smoke_test_results.json"
    with open(results_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"\n结果已保存到: {results_file}")
    
    # 生成摘要报告
    summary = {
        'timestamp': datetime.now().isoformat(),
        'dataset': dataset,
        'embedding_model': args.model,
        'total_experiments': len(all_results),
        'successful': sum(1 for r in all_results if r['success']),
        'failed': sum(1 for r in all_results if not r['success'])
    }
    
    if summary['successful'] > 0:
        successful_results = [r for r in all_results if r['success']]
        best_result = max(successful_results, key=lambda x: x['metrics']['ndcg_at_10'])
        summary['best_config'] = {
            'name': best_result['config']['name'],
            'ndcg_at_10': best_result['metrics']['ndcg_at_10']
        }
        
        print(f"\n{'='*60}")
        print("烟雾测试摘要")
        print(f"{'='*60}")
        print(f"总实验数: {summary['total_experiments']}")
        print(f"成功: {summary['successful']}")
        print(f"失败: {summary['failed']}")
        if summary['successful'] > 0:
            print(f"最佳配置: {summary['best_config']['name']}")
            print(f"最佳NDCG@10: {summary['best_config']['ndcg_at_10']:.4f}")
        
        # 成功标准检查
        if summary['successful'] == summary['total_experiments']:
            print("\n✅ 烟雾测试成功！所有配置都运行完成")
            print("准备进入阶段2：chunk_size扫描")
        else:
            print("\n❌ 烟雾测试部分失败，请检查错误信息")
    else:
        print("\n❌ 烟雾测试失败，所有配置都运行失败")
        print("请检查DashScope API密钥和网络连接")
    
    # 保存摘要
    summary_file = output_dir / "smoke_test_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n摘要已保存到: {summary_file}")
    print(f"MLflow UI: http://localhost:5000" if args.track else "")

if __name__ == "__main__":
    main()