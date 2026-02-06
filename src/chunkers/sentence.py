from typing import Dict, Any, List
from .base import BaseChunker, Chunk
import re


class SentenceChunker(BaseChunker):
    """基于句子切分器"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.max_sentences = config.get('max_sentences', 5)
        self.min_sentences = config.get('min_sentences', 1)
        self.tokenizer = config.get('tokenizer', 'regex')
    
    def chunk(self, text: str) -> List[Chunk]:
        """基于句子边界切分"""
        self.chunks = []
        
        if not text:
            return self.chunks
        
        # 简单的句子分割（原型版）
        sentences = self._split_sentences(text)
        
        # 分组成块
        chunk_id = 0
        current_sentences = []
        current_start = 0
        sentence_starts = self._get_sentence_starts(text, sentences)
        
        for i, sentence in enumerate(sentences):
            current_sentences.append(sentence)
            
            if len(current_sentences) >= self.max_sentences or \
               (len(current_sentences) >= self.min_sentences and 
                self._is_good_break_point(sentence)):
                
                chunk_text = ' '.join(current_sentences)
                chunk_end = sentence_starts[i] + len(sentence)
                
                chunk = Chunk(
                    content=chunk_text,
                    start_idx=current_start,
                    end_idx=chunk_end,
                    metadata={
                        'chunker_type': 'sentence',
                        'num_sentences': len(current_sentences),
                        'tokenizer': self.tokenizer
                    },
                    chunk_id=f"{self.config.get('doc_id', 'doc')}_{chunk_id}"
                )
                
                self.chunks.append(chunk)
                chunk_id += 1
                
                # 更新起始位置
                current_start = chunk_end
                current_sentences = []
        
        # 添加剩余句子
        if current_sentences:
            chunk_text = ' '.join(current_sentences)
            chunk = Chunk(
                content=chunk_text,
                start_idx=current_start,
                end_idx=len(text),
                metadata={
                    'chunker_type': 'sentence',
                    'num_sentences': len(current_sentences),
                    'tokenizer': self.tokenizer
                },
                chunk_id=f"{self.config.get('doc_id', 'doc')}_{chunk_id}"
            )
            self.chunks.append(chunk)
        
        return self.chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """简单的句子分割"""
        # 使用正则表达式分割句子
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _get_sentence_starts(self, text: str, sentences: List[str]) -> List[int]:
        """获取每个句子在原文中的起始位置"""
        starts = []
        current_pos = 0
        for sentence in sentences:
            pos = text.find(sentence, current_pos)
            if pos != -1:
                starts.append(pos)
                current_pos = pos + len(sentence)
            else:
                starts.append(current_pos)
        return starts
    
    def _is_good_break_point(self, sentence: str) -> bool:
        """判断是否是好的切分点"""
        # 简单启发式：以句号结尾的句子
        return sentence.strip().endswith(('.', '!', '?'))