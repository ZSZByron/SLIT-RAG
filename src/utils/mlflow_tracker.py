import mlflow
import mlflow.sklearn
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd

class ExperimentTracker:
    """MLflow实验跟踪器"""
    
    def __init__(self, tracking_uri: str = "./mlflow_runs", experiment_name: Optional[str] = None):
        mlflow.set_tracking_uri(tracking_uri)
        
        if experiment_name is None:
            experiment_name = f"chunking_validation_{datetime.now().strftime('%Y%m%d')}"
        
        self.experiment_name = experiment_name
        mlflow.set_experiment(self.experiment_name)
        
        print(f"MLflow tracking initialized: {tracking_uri}")
        print(f"Experiment: {experiment_name}")
    
    def log_experiment(self, 
                      config: Dict[str, Any], 
                      metrics: Dict[str, float], 
                      artifacts: List[str] = None, 
                      tags: Dict[str, str] = None,
                      run_name: Optional[str] = None) -> str:
        """
        记录实验
        
        Args:
            config: 实验配置
            metrics: 评估指标
            artifacts: 要记录的文件路径列表
            tags: 实验标签
            run_name: 运行名称
            
        Returns:
            运行ID
        """
        with mlflow.start_run(run_name=run_name):
            # 记录参数（展平嵌套字典）
            flat_config = self._flatten_dict(config)
            mlflow.log_params(flat_config)
            
            # 记录指标
            mlflow.log_metrics(metrics)
            
            # 记录标签
            if tags:
                mlflow.set_tags(tags)
            
            # 记录artifacts（结果文件、可视化图表）
            if artifacts:
                for artifact_path in artifacts:
                    if Path(artifact_path).exists():
                        mlflow.log_artifact(artifact_path)
            
            return mlflow.active_run().info.run_id
    
    def log_experiment_series(self, 
                             experiments: List[Dict[str, Any]], 
                             experiment_name: Optional[str] = None) -> None:
        """
        批量记录实验
        
        Args:
            experiments: 实验列表，每个实验包含config和metrics
            experiment_name: 实验名称
        """
        if experiment_name:
            with mlflow.start_run(run_name=experiment_name, nested=True) as parent_run:
                parent_run_id = parent_run.info.run_id
                
                for i, exp in enumerate(experiments):
                    with mlflow.start_run(run_name=f"exp_{i}", nested=True) as child_run:
                        # 记录参数
                        mlflow.log_params(self._flatten_dict(exp['config']))
                        
                        # 记录指标
                        mlflow.log_metrics(exp['metrics'])
        else:
            for i, exp in enumerate(experiments):
                with mlflow.start_run(run_name=f"exp_{i}") as run:
                    mlflow.log_params(self._flatten_dict(exp['config']))
                    mlflow.log_metrics(exp['metrics'])
    
    def compare_runs(self, 
                   metric: str = "ndcg_at_10", 
                   top_n: int = 10,
                   ascending: bool = False) -> pd.DataFrame:
        """
        对比实验结果
        
        Args:
            metric: 对比的指标名称
            top_n: 返回Top N个实验
            ascending: 是否升序排列（False表示降序，越大越好）
            
        Returns:
            包含实验对比的DataFrame
        """
        from mlflow.tracking import MlflowClient
        client = MlflowClient()
        
        experiment = client.get_experiment_by_name(self.experiment_name)
        if not experiment:
            print(f"Experiment {self.experiment_name} not found")
            return pd.DataFrame()
        
        runs = client.search_runs(experiment_ids=[experiment.experiment_id])
        
        if not runs:
            print("No runs found in experiment")
            return pd.DataFrame()
        
        # 提取关键信息
        run_data = []
        for run in runs:
            metrics = run.data.metrics
            params = run.data.params
            
            if metric in metrics:
                run_data.append({
                    'run_id': run.info.run_id,
                    'status': run.info.status,
                    metric: metrics[metric],
                    'config_id': params.get('config_id', 'unknown'),
                    'chunker_type': params.get('chunker_type', 'unknown'),
                    'chunk_size': params.get('chunk_size', 'unknown'),
                    'alpha': params.get('alpha', 'unknown'),
                    'start_time': datetime.fromtimestamp(run.info.start_time / 1000),
                    'run_name': run.info.run_name
                })
        
        # 转换为DataFrame并排序
        df = pd.DataFrame(run_data)
        if not df.empty:
            df = df.sort_values(by=metric, ascending=ascending).head(top_n)
        
        return df
    
    def get_best_config(self, metric: str = "ndcg_at_10") -> Dict[str, Any]:
        """
        获取最佳配置
        
        Args:
            metric: 优化指标
            
        Returns:
            最佳配置和指标
        """
        df = self.compare_runs(metric=metric, top_n=1)
        if df.empty:
            return {}
        
        best_run = df.iloc[0]
        return {
            'run_id': best_run['run_id'],
            'config_id': best_run['config_id'],
            'chunker_type': best_run['chunker_type'],
            'metric_value': best_run[metric],
            'config': {
                'chunker_type': best_run['chunker_type'],
                'chunk_size': best_run['chunk_size'],
                'alpha': best_run['alpha']
            }
        }
    
    def _flatten_dict(self, d: Dict[str, Any], parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
        """展平嵌套字典"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)
    
    def save_results_to_csv(self, filepath: str, metric: str = "ndcg_at_10") -> None:
        """保存实验结果到CSV文件"""
        df = self.compare_runs(metric=metric, top_n=100)
        if not df.empty:
            df.to_csv(filepath, index=False)
            print(f"Results saved to {filepath}")
        else:
            print("No results to save")