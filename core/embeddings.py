from typing import List
import google.generativeai as genai
import numpy as np
from config.settings import settings

class GeminiEmbeddings:
    """Gemini Embedding Wrapper (FINAL FIX)"""

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_EMBEDDING_MODEL  # text-embedding-004

    def embed_text(self, text: str) -> List[float]:
        try:
            result = genai.embed_content(
                model=self.model,
                content=text
            )
            return result["embedding"]   # FIXED
        except Exception as e:
            print("Gemini embedding error:", e)
            return []

    def embed_query(self, query: str) -> List[float]:
        try:
            result = genai.embed_content(
                model=self.model,
                content=query
            )
            return result["embedding"]   # FIXED
        except Exception as e:
            print("Gemini embedding error:", e)
            return []

    @staticmethod
    def cosine_similarity(vec1, vec2) -> float:
        if not vec1 or not vec2:
            return 0.0

        v1, v2 = np.array(vec1), np.array(vec2)
        if v1.size == 0 or v2.size == 0:
            return 0.0

        return float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))
