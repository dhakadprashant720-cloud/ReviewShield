import sys

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

from src.exception import CustomException
from src.logger import logger
from src.utils import clean_text, load_config


class DataTransformation:
    def __init__(self, config: dict | None = None):
        self.config = config or load_config()

    def transform(self, df: pd.DataFrame):
        """Clean text, split, and fit TF-IDF on the training split only."""
        try:
            df = df.copy()
            df["clean_text"] = df["text"].astype(str).apply(clean_text)
            df = df[df["clean_text"] != ""]

            tr = self.config["training"]
            X_train, X_test, y_train, y_test = train_test_split(
                df["clean_text"], df["label"],
                test_size=tr["test_size"], random_state=tr["random_state"], stratify=df["label"],
            )

            t = self.config["tfidf"]
            vectorizer = TfidfVectorizer(
                stop_words=t["stop_words"], max_features=t["max_features"],
                ngram_range=tuple(t["ngram_range"]), min_df=t["min_df"],
            )
            X_train_tfidf = vectorizer.fit_transform(X_train)
            X_test_tfidf = vectorizer.transform(X_test)
            logger.info("TF-IDF train=%s test=%s", X_train_tfidf.shape, X_test_tfidf.shape)
            return X_train_tfidf, X_test_tfidf, y_train, y_test, vectorizer
        except Exception as e:
            raise CustomException(e, sys)
