from typing import Dict, Any, List
from .base import BaseChunker, Chunk


class FixedSizeChunker(BaseChunker):
    """固定大小切分器"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.chunk_size = config.get('chunk_size', 512)
        self.chunk_overlap = config.get('chunk_overlap', 0)
        
        # 默认使用简单的字符计数
        # 完整版可以使用tiktoken进行token计数
        self.use_token_counting = config.get('use_token_counting', False)
    
    def chunk(self, text: str) -> List[Chunk]:
        """按固定大小切分文本"""
        self.chunks = []
        
        if not text:
            return self.chunks
        
        overlap_size = int(self.chunk_size * self.chunk_overlap)
        
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            
            chunk = Chunk(
                content=text[start:end],
                start_idx=start,
                end_idx=end,
                metadata={
                    'chunker_type': 'fixed_size',
                    'chunk_size': self.chunk_size,
                    'overlap': self.chunk_overlap
                },
                chunk_id=f"{self.config.get('doc_id', 'doc')}_{chunk_id}"
            )
            
            self.chunks.append(chunk)
            chunk_id += 1
            
            # 移动起始位置，考虑重叠
            if end >= len(text):
                break
            
            start = end - overlap_size
            if start >= len(text):
                break
        
        return self.chunks