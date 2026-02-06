from typing import Dict, Any, List
from .base import BaseChunker, Chunk


class RecursiveChunker(BaseChunker):
    """递归切分器"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.chunk_size = config.get('chunk_size', 512)
        self.chunk_overlap = config.get('chunk_overlap', 0.2)
        self.separators = config.get('separators', ["\n\n", "\n", " ", ""])
    
    def chunk(self, text: str) -> List[Chunk]:
        """递归切分文本"""
        self.chunks = []
        self._recursive_split(text)
        
        # 添加chunk_id
        for i, chunk in enumerate(self.chunks):
            chunk.chunk_id = f"{self.config.get('doc_id', 'doc')}_{i}"
            chunk.metadata['chunker_type'] = 'recursive'
            chunk.metadata['chunk_size'] = self.chunk_size
            chunk.metadata['overlap'] = self.chunk_overlap
        
        return self.chunks
    
    def _recursive_split(self, text: str, separator_idx: int = 0):
        """递归切分实现"""
        # 如果文本足够小，直接返回
        if len(text) <= self.chunk_size:
            self.chunks.append(Chunk(
                content=text,
                start_idx=0,
                end_idx=len(text),
                metadata={},
                chunk_id=""
            ))
            return
        
        # 如果没有更多分隔符，强制切分
        if separator_idx >= len(self.separators):
            self._force_split(text)
            return
        
        separator = self.separators[separator_idx]
        
        # 使用分隔符分割
        if separator:
            splits = text.split(separator)
        else:
            splits = list(text)
        
        # 合并小的分割
        combined = self._combine_splits(splits, separator)
        
        # 递归处理每个部分
        current_start = 0
        for part in combined:
            if len(part) <= self.chunk_size:
                self.chunks.append(Chunk(
                    content=part,
                    start_idx=current_start,
                    end_idx=current_start + len(part),
                    metadata={},
                    chunk_id=""
                ))
                current_start += len(part) + len(separator)
            else:
                self._recursive_split(part, separator_idx + 1)
                current_start += len(part) + len(separator)
    
    def _combine_splits(self, splits: List[str], separator: str) -> List[str]:
        """合并小于块大小的分割"""
        combined = []
        current = splits[0] if splits else ""
        
        for split in splits[1:]:
            if len(current) + len(separator) + len(split) <= self.chunk_size:
                current += separator + split
            else:
                combined.append(current)
                current = split
        
        if current:
            combined.append(current)
        
        return combined
    
    def _force_split(self, text: str):
        """强制切分文本"""
        start = 0
        overlap = int(self.chunk_size * self.chunk_overlap)
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            
            self.chunks.append(Chunk(
                content=text[start:end],
                start_idx=start,
                end_idx=end,
                metadata={},
                chunk_id=""
            ))
            
            start = end - overlap
            if start >= len(text):
                break