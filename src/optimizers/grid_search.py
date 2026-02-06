import itertools
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, asdict
import yaml
import json
from pathlib import Path

@dataclass
class ExperimentConfig:
    """实验配置"""
    config_id: str
    chunker_type: str
    chunker_params: Dict[str, Any]
    embedding_model: str
    embedding_params: Dict[str, Any]
    alpha: float
    dataset: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ExperimentConfig':
        """从字典创建"""
        return cls(**data)
    
    def to_file(self, filepath: Path) -> None:
        """保存到文件"""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def from_file(cls, filepath: Path) -> 'ExperimentConfig':
        """从文件加载"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)

class GridSearchGenerator:
    """网格搜索参数生成器"""
    
    def __init__(self, config_path: str = "config/grid_search_config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
    
    def generate_chunk_size_scan_configs(self, 
                                       dataset: str = "scifact",
                                       embedding_model: str = "qwen3-embedding-4b",
                                       alphas: List[float] = None) -> List[ExperimentConfig]:
        """生成chunk_size单维扫描配置"""
        if alphas is None:
            alphas = self.config['hybrid']['alpha']
        
        configs = []
        
        # 遍历所有切分器类型
        for chunker_type, chunker_params in self.config['chunkers'].items():
            # 生成chunk_size组合（单维扫描）
            if 'chunk_size' in chunker_params:
                chunk_sizes = chunker_params['chunk_size']
                
                # 获取其他固定参数
                other_params = {k: v for k, v in chunker_params.items() if k != 'chunk_size'}
                
                for chunk_size in chunk_sizes:
                    # 构建切分器参数
                    full_chunker_params = {**other_params, 'chunk_size': chunk_size}
                    
                    # 生成配置ID
                    config_id = f"{chunker_type}_size{chunk_size}"
                    
                    config = ExperimentConfig(
                        config_id=config_id,
                        chunker_type=chunker_type,
                        chunker_params=full_chunker_params,
                        embedding_model=embedding_model,
                        embedding_params={'batch_size': 64, 'normalize': True},
                        alpha=0.5,  # 固定alpha
                        dataset=dataset
                    )
                    configs.append(config)
        
        return configs
    
    def generate_fine_tuning_configs(self,
                                    chunk_size_range: Tuple[int, int] = (512, 768),
                                    dataset: str = "scidocs",
                                    embedding_model: str = "qwen3-embedding-4b") -> List[ExperimentConfig]:
        """生成精细调优配置"""
        configs = []
        min_size, max_size = chunk_size_range
        
        # 精细的chunk_size步长
        chunk_sizes = list(range(min_size, max_size + 1, 64))
        overlaps = [0.1, 0.15, 0.2, 0.25]
        alphas = [0.3, 0.4, 0.5, 0.6]
        
        # 专注于表现最好的切分器（假设是fixed_size和recursive）
        for chunker_type in ['fixed_size', 'recursive']:
            for chunk_size in chunk_sizes:
                for overlap in overlaps:
                    for alpha in alphas:
                        # 构建切分器参数
                        chunker_params = {
                            'chunk_size': chunk_size,
                            'chunk_overlap': overlap
                        }
                        
                        if chunker_type == 'recursive':
                            chunker_params['separators'] = ["\n\n", "\n", " ", ""]
                        
                        # 生成配置ID
                        config_id = f"{chunker_type}_{chunk_size}_{overlap}_{alpha}"
                        
                        config = ExperimentConfig(
                            config_id=config_id,
                            chunker_type=chunker_type,
                            chunker_params=chunker_params,
                            embedding_model=embedding_model,
                            embedding_params={'batch_size': 64, 'normalize': True},
                            alpha=alpha,
                            dataset=dataset
                        )
                        configs.append(config)
        
        return configs
    
    def generate_all_configs(self, dataset: str = "scifact") -> List[ExperimentConfig]:
        """生成所有参数组合（完整网格搜索）"""
        configs = []
        
        # 遍历所有切分器类型
        for chunker_type, chunker_params in self.config['chunkers'].items():
            # 生成切分器参数组合
            chunker_param_combinations = self._generate_param_combinations(chunker_params)
            
            # 遍历嵌入模型
            for embedding_model in self.config['embeddings']['models']:
                for batch_size in self.config['embeddings']['batch_size']:
                    # 遍历alpha值
                    for alpha in self.config['hybrid']['alpha']:
                        # 生成所有组合
                        for chunker_params_dict in chunker_param_combinations:
                            # 生成配置ID
                            config_id = f"{chunker_type}_{embedding_model}_{alpha}"
                            
                            config = ExperimentConfig(
                                config_id=config_id,
                                chunker_type=chunker_type,
                                chunker_params=chunker_params_dict,
                                embedding_model=embedding_model,
                                embedding_params={'batch_size': batch_size, 'normalize': True},
                                alpha=alpha,
                                dataset=dataset
                            )
                            configs.append(config)
        
        print(f"Generated {len(configs)} parameter combinations")
        return configs
    
    def _generate_param_combinations(self, params: Dict) -> List[Dict]:
        """生成参数的所有组合"""
        keys = list(params.keys())
        values = [params[key] if isinstance(params[key], list) else [params[key]] 
                  for key in keys]
        
        combinations = []
        for combination in itertools.product(*values):
            param_dict = dict(zip(keys, combination))
            combinations.append(param_dict)
        
        return combinations