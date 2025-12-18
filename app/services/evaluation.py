from typing import Dict, List
import numpy as np
from sentence_transformers import SentenceTransformer, util
from app.core.config import settings

class EvaluationService:
    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            # Load the same model used for RAG
            cls._model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return cls._model

    @classmethod
    def calculate_agreement_score(cls, round_1_opinions: Dict[str, str]) -> float:
        """
        Calculates the average pairwise cosine similarity between agent opinions.
        Higher score (closer to 1.0) implies higher consensus/agreement.
        """
        if not round_1_opinions or len(round_1_opinions) < 2:
            return 0.0

        texts = list(round_1_opinions.values())
        model = cls.get_model()
        embeddings = model.encode(texts)

        # Calculate pairwise cosine similarities
        cosine_scores = util.cos_sim(embeddings, embeddings)
        
        # Exclude self-similarity (diagonal is always 1.0)
        # Get upper triangle values
        rows, cols = cosine_scores.shape
        similarities = []
        for i in range(rows):
            for j in range(i + 1, cols):
                similarities.append(cosine_scores[i][j].item())

        if not similarities:
            return 0.0
            
        return sum(similarities) / len(similarities)

    @staticmethod
    def log_session_metrics(query: str, round_1_outputs: Dict[str, str]):
        """
        Log metrics for a council session.
        """
        agreement = EvaluationService.calculate_agreement_score(round_1_outputs)
        print(f"[METRICS] Session Query: {query}")
        print(f"[METRICS] Agreement Score: {agreement:.4f}")
        return agreement
