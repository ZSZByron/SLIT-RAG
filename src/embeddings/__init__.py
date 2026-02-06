from .base_embedding import BaseEmbedding, EmbeddingConfig
from .dashscope_embedding import DashScopeEmbedding

__all__ = [
    'BaseEmbedding',
    'EmbeddingConfig', 
    'DashScopeEmbedding'
]

def create_embedding_model(model_type: str, **kwargs):
    """
    工厂函数：创建嵌入模型
    
    Args:
        model_type: 模型类型 ('dashscope', 'local')
        **kwargs: 模型参数
        
    Returns:
        嵌入模型实例
    """
    if model_type == 'dashscope':
        return DashScopeEmbedding(**kwargs)
    else:
        raise ValueError(f"Unsupported model type: {model_type}")