import os
import dashscope
from typing import List, Optional
import numpy as np
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import logging
from .base_embedding import BaseEmbedding, EmbeddingConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DashScopeEmbedding(BaseEmbedding):
    """阿里云DashScope嵌入模型"""
    
    # 支持的模型列表
    MODELS = {
        "qwen3-embedding-4b": EmbeddingConfig(
            model_name="qwen3-embedding-4b",
            dimension=1024,  # Qwen3 4B参数
            max_sequence_length=2048,
            batch_size=32  # A100可用64-128
        ),
        "text-embedding-v2": EmbeddingConfig(
            model_name="text-embedding-v2",
            dimension=768,    # 通用文本嵌入
            max_sequence_length=2048,
            batch_size=64
        ),
        "text-embedding-v1": EmbeddingConfig(
            model_name="text-embedding-v1",
            dimension=512,    # v1版本
            max_sequence_length=2048,
            batch_size=64
        ),
    }
    
    def __init__(self, model_name: str = "qwen3-embedding-4b", 
                 api_key: Optional[str] = None, 
                 batch_size: Optional[int] = None,
                 max_retries: int = 3):
        """
        Args:
            model_name: 模型名称
            api_key: DashScope API密钥
            batch_size: 批处理大小（A100可用64-128）
            max_retries: 最大重试次数
        """
        # 验证模型名称
        if model_name not in self.MODELS:
            raise ValueError(f"Unsupported model: {model_name}. Choose from {list(self.MODELS.keys())}")
        
        config = self.MODELS[model_name]
        if batch_size:
            config.batch_size = batch_size
            
        super().__init__(config)
        
        self.max_retries = max_retries
        
        # 设置API密钥
        if api_key:
            dashscope.api_key = api_key
        elif 'DASHSCOPE_API_KEY' in os.environ:
            dashscope.api_key = os.environ['DASHSCOPE_API_KEY']
        elif 'DASHSCOPE_API_KEY_FILE' in os.environ:
            with open(os.environ['DASHSCOPE_API_KEY_FILE'], 'r') as f:
                dashscope.api_key = f.read().strip()
        elif not dashscope.api_key:
            raise ValueError("DashScope API key not provided. Set DASHSCOPE_API_KEY or DASHSCOPE_API_KEY_FILE environment variable")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((dashscope.errors.ApiServerError, 
                                       dashscope.errors.ApiNetworkError,
                                       dashscope.errors.ApiTimeout))
    )
    def _call_api(self, texts: List[str]) -> List[List[float]]:
        """调用DashScope API（带重试）"""
        
        try:
            result = dashscope.TextEmbedding.call(
                model=self.model_name,
                input=texts,
                text_type="document"
            )
            
            # 检查结果
            if result['status_code'] != 200:
                logger.error(f"API error: {result}")
                if 'code' in result and result['code'] == 'InvalidParameter':
                    # 可能是文本太长，尝试截断
                    truncated_texts = [text[:8000] for text in texts]  # 保守估计
                    result = dashscope.TextEmbedding.call(
                        model=self.model_name,
                        input=truncated_texts,
                        text_type="document"
                    )
                    if result['status_code'] != 200:
                        raise dashscope.errors.ApiError(f"API returned status {result['status_code']}")
                else:
                    raise dashscope.errors.ApiError(f"API returned status {result['status_code']}")
            
            # 提取embeddings
            embeddings = [item['embedding'] for item in result['output']['embeddings']]
            return embeddings
            
        except Exception as e:
            logger.error(f"API call failed: {e}")
            raise
    
    def encode(self, texts: List[str], **kwargs) -> np.ndarray:
        """
        编码文本为向量
        
        Args:
            texts: 文本列表
            **kwargs: 额外参数
            
        Returns:
            numpy数组，shape=(len(texts), dimension)
        """
        if not texts:
            return np.array([])
        
        all_embeddings = []
        
        # 分批处理
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            
            try:
                batch_embeddings = self._call_api(batch)
                all_embeddings.extend(batch_embeddings)
                
            except Exception as e:
                logger.error(f"Failed to encode batch {i}-{i+len(batch)}: {e}")
                # 返回零向量作为fallback
                all_embeddings.extend([np.zeros(self.dimension) for _ in batch])
        
        result = np.array(all_embeddings)
        
        # 归一化（如果需要）
        if self.normalize:
            result = result / np.linalg.norm(result, axis=1, keepdims=True)
        
        return result
    
    def get_dimension(self) -> int:
        return self.dimension