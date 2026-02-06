from abc import ABC, abstractmethod
from typing import List, Optional
import numpy as np
from dataclasses import dataclass

@dataclass
class EmbeddingConfig:
    """嵌入模型配置"""
    model_name: str
    dimension: int
    max_sequence_length: int = 512
    batch_size: int = 64
    normalize: bool = True

class BaseEmbedding(ABC):
    """嵌入模型基类"""
    
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self.model_name = config.model_name
        self.dimension = config.dimension
        self.batch_size = config.batch_size
        self.normalize = config.normalize
    
    @abstractmethod
    def encode(self, texts: List[str], **kwargs) -> np.ndarray:
        """
        编码文本为向量
        
        Args:
            texts: 文本列表
            **kwargs: 额外参数
            
        Returns:
            numpy数组，shape=(len(texts), dimension)
        """
        pass
    
    @abstractmethod
    def get_dimension(self) -> int:
        """获取向量维度"""
        pass
    
    def batch_encode(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """批量编码（自动分批）"""
        from tqdm import tqdm
        
        all_embeddings = []
        batches = [texts[i:i + self.batch_size] for i in range(0, len(texts), self.batch_size)]
        
        for batch in (tqdm(batches, desc="Encoding") if show_progress else batches):
            embeddings = self.encode(batch)
            all_embeddings.append(embeddings)
        
        result = np.vstack(all_embeddings)
        
        # 归一化（如果需要）
        if self.normalize:
            result = result / np.linalg.norm(result, axis=1, keepdims=True)
        
        return result
    
    def get_config(self) -> EmbeddingConfig:
        """获取配置"""
        return self.config
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.model_name}, dim={self.dimension}, batch_size={self.batch_size})"