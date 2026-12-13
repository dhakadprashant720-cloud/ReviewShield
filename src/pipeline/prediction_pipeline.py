import math
import sys
import threading
from collections.abc import Iterable

from src.exception import CustomException
from src.utils import clean_text, load_config, load_object, resolve


class PredictionPipeline:
    """Loads the saved TF-IDF vectorizer + classifier once and scores reviews.

    The best model is a LinearSVC, which has no predict_proba, so `fake_score`
    is a sigmoid of the SVM decision value: higher means more likely fake.
    It is a ranking signal, not a calibrated probability.
    """

    def __init__(self, config: dict | None = None):
        config = config or load_config()
        self.model = load_object(resolve(config["paths"]["model"]))
        self.vectorizer = load_object(resolve(config["paths"]["vectorizer"]))

    def predict(self, reviews: Iterable[str]) -> list[dict]:
        try:
            reviews = list(reviews)
            vectors = self.vectorizer.transform([clean_text(r) for r in reviews])
            scores = self.model.decision_function(vectors)
            out = []
            for s in scores:
                fake_score = 1.0 / (1.0 + math.exp(-float(s)))
                out.append({
                    "label": "fake" if s > 0 else "genuine",
                    "is_fake": bool(s > 0),
                    "fake_score": round(fake_score, 4),
                })
            return out
        except Exception as e:
            raise CustomException(e, sys)


_lock = threading.Lock()
_instance: PredictionPipeline | None = None


def get_pipeline() -> PredictionPipeline:
    global _instance
    if _instance is None:
        with _lock:
            if _instance is None:
                _instance = PredictionPipeline()
    return _instance
