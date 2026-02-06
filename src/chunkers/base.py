from typing import List, Dict, Any, Union, Sequence
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Chunk:
    """文本块数据结构"""
    content: str
    start_idx: int
    end_idx: int
    metadata: Dict[str, Any]
    chunk_id: str


class BaseChunker(ABC):
    """切分器基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.chunks: List[Chunk] = []
    
    @abstractmethod
    def chunk(self, text: str) -> List[Chunk]:
        """
        对文本进行切分
        
        Args:
            text: 待切分的文本
            
        Returns:
            切分后的块列表
        """
        pass
    
    def get_chunk_metadata(self, text: str) -> Dict[str, Any]:
        """
        获取切分元数据
        
        Returns:
            包含块数、平均大小、方差等信息的字典
        """
        chunks = self.chunk(text)
        chunk_lengths = [float(len(chunk.content)) for chunk in chunks]
        
        if not chunk_lengths:
            return {
                "num_chunks": 0,
                "avg_chunk_length": 0,
                "min_chunk_length": 0,
                "max_chunk_length": 0,
                "std_chunk_length": 0
            }
        
        return {
            "num_chunks": len(chunks),
            "avg_chunk_length": sum(chunk_lengths) / len(chunks),
            "min_chunk_length": min(chunk_lengths),
            "max_chunk_length": max(chunk_lengths),
            "std_chunk_length": self._std_dev(chunk_lengths)
        }
    
    def _std_dev(self, values: List[Union[int, float]]) -> float:
        """计算标准差"""
        if len(values) < 2:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
