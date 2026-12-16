"""
Embedding 服务 - 文本向量化
支持多种后端：OpenAI、HuggingFace、本地模型
"""
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


class EmbeddingService:
    """文本嵌入服务。"""
    
    def __init__(self, provider: str = "openai", model_name: Optional[str] = None):
        self.provider = provider
        self.model_name = model_name or self._default_model(provider)
        self._client = None
    
    @staticmethod
    def _default_model(provider: str) -> str:
        """返回各提供商的默认模型。"""
        defaults = {
            "openai": "text-embedding-ada-002",
            "huggingface": "sentence-transformers/all-MiniLM-L6-v2",
            "local": "BAAI/bge-large-zh-v1.5",
        }
        return defaults.get(provider, defaults["openai"])
    
    def encode(self, text: str) -> List[float]:
        """将单个文本转换为向量。"""
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")
        
        vectors = self.batch_encode([text])
        return vectors[0] if vectors else []
    
    def batch_encode(self, texts: List[str]) -> List[List[float]]:
        """批量编码文本为向量。"""
        if not texts:
            return []
        
        # 过滤空文本
        valid_texts = [t for t in texts if t and t.strip()]
        if not valid_texts:
            return []
        
        try:
            if self.provider == "openai":
                return self._encode_openai(valid_texts)
            elif self.provider == "huggingface":
                return self._encode_huggingface(valid_texts)
            elif self.provider == "local":
                return self._encode_local(valid_texts)
            else:
                raise ValueError(f"不支持的 embedding 提供商: {self.provider}")
        except Exception as e:
            logger.error(f"Embedding 生成失败: {e}")
            raise
    
    def _encode_openai(self, texts: List[str]) -> List[List[float]]:
        """使用 OpenAI API 生成 embedding。"""
        try:
            from openai import OpenAI
            
            if not self._client:
                api_key = self._get_openai_api_key()
                if not api_key:
                    raise RuntimeError("未配置 OpenAI API Key，请在 .env 中设置 OPENAI_API_KEY")
                self._client = OpenAI(api_key=api_key)
            
            response = self._client.embeddings.create(
                model=self.model_name,
                input=texts,
            )
            
            return [item.embedding for item in response.data]
        
        except ImportError:
            raise RuntimeError("请安装 openai 库: pip install openai")
    
    def _encode_huggingface(self, texts: List[str]) -> List[List[float]]:
        """使用 HuggingFace Transformers 生成本地 embedding。"""
        try:
            from sentence_transformers import SentenceTransformer
            
            if not self._client:
                logger.info(f"加载 HuggingFace 模型: {self.model_name}")
                self._client = SentenceTransformer(self.model_name)
            
            embeddings = self._client.encode(texts, show_progress_bar=False)
            return embeddings.tolist()
        
        except ImportError:
            raise RuntimeError("请安装 sentence-transformers: pip install sentence-transformers")
    
    def _encode_local(self, texts: List[str]) -> List[List[float]]:
        """使用本地 BGE 模型生成 embedding（中文优化）。"""
        try:
            from FlagEmbedding import FlagModel
            
            if not self._client:
                logger.info(f"加载本地 BGE 模型: {self.model_name}")
                self._client = FlagModel(self.model_name, use_fp16=True)
            
            embeddings = self._client.encode(texts)
            return embeddings.tolist()
        
        except ImportError:
            raise RuntimeError("请安装 FlagEmbedding: pip install FlagEmbedding")
    
    def _get_openai_api_key(self) -> Optional[str]:
        """从环境变量或配置获取 OpenAI API Key。"""
        import os
        return os.getenv("OPENAI_API_KEY") or os.getenv("EMBEDDING_API_KEY")


# 全局单例
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """获取全局 embedding 服务实例。"""
    global _embedding_service
    if _embedding_service is None:
        import os
        provider = os.getenv("EMBEDDING_PROVIDER", "openai")
        model = os.getenv("EMBEDDING_MODEL","bge-m3")
        base_url = os.getenv("EMBEDDING_BASE_URL","http://10.21.41.59:8006/v1")
        _embedding_service = EmbeddingService(provider=provider, model_name=model)
    return _embedding_service


def reset_embedding_service():
    """重置全局服务（用于测试）。"""
    global _embedding_service
    _embedding_service = None
