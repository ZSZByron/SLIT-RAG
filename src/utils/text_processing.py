from typing import List
import re


class TextPreprocessor:
    """文本预处理工具"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
        
        Returns:
            清理后的文本
        """
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留标点）
        text = re.sub(r'[^\w\s\.\!\?\,\;\:\-\'\"]', '', text)
        
        # 去除首尾空格
        text = text.strip()
        
        return text
    
    @staticmethod
    def tokenize(text: str) -> List[str]:
        """
        简单分词
        
        Args:
            text: 输入文本
        
        Returns:
            词汇列表
        """
        return text.lower().split()
    
    @staticmethod
    def count_tokens(text: str) -> int:
        """
        估算token数量
        
        Args:
            text: 输入文本
        
        Returns:
            估算的token数
        """
        # 简单估算：4个字符约等于1个token
        return len(text) // 4
    
    @staticmethod
    def truncate_text(text: str, max_length: int) -> str:
        """
        截断文本到指定长度
        
        Args:
            text: 输入文本
            max_length: 最大长度
        
        Returns:
            截断后的文本
        """
        if len(text) <= max_length:
            return text
        
        return text[:max_length-3] + "..."