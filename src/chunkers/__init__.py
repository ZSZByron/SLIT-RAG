from .base import BaseChunker, Chunk
from .fixed_size import FixedSizeChunker
from .recursive import RecursiveChunker
from .sliding_window import SlidingWindowChunker
from .sentence import SentenceChunker


__all__ = [
    'BaseChunker',
    'Chunk',
    'FixedSizeChunker',
    'RecursiveChunker',
    'SlidingWindowChunker',
    'SentenceChunker'
]


def create_chunker(chunker_type: str, config: dict) -> BaseChunker:
    """
    工厂函数：根据类型创建切分器
    
    Args:
        chunker_type: 切分器类型
        config: 配置字典
    
    Returns:
        切分器实例
    """
    chunker_map = {
        'fixed_size': FixedSizeChunker,
        'recursive': RecursiveChunker,
        'sliding_window': SlidingWindowChunker,
        'sentence': SentenceChunker
    }
    
    if chunker_type not in chunker_map:
        raise ValueError(f"Unknown chunker type: {chunker_type}")
    
    return chunker_map[chunker_type](config)