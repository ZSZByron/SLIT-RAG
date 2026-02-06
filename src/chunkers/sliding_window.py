from typing import Dict, Any, List
from .base import BaseChunker, Chunk


class SlidingWindowChunker(BaseChunker):
    """滑动窗口切分器"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.window_size = config.get('window_size', 512)
        self.stride = config.get('stride', 256)  # 默认50% overlap
        self.unit = config.get('unit', 'tokens')
    
    def chunk(self, text: str) -> List[Chunk]:
        """滑动窗口切分"""
        self.chunks = []
        
        if not text:
            return self.chunks
        
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = min(start + self.window_size, len(text))
            
            chunk = Chunk(
                content=text[start:end],
                start_idx=start,
                end_idx=end,
                metadata={
                    'chunker_type': 'sliding_window',
                    'window_size': self.window_size,
                    'stride': self.stride
                },
                chunk_id=f"{self.config.get('doc_id', 'doc')}_{chunk_id}"
            )
            
            self.chunks.append(chunk)
            chunk_id += 1
            
            # 移动窗口
            if end >= len(text):
                break
            
            start += self.stride
            if start >= len(text):
                break
        
        return self.chunks