import sys

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

from src.exception import CustomException
from src.logger import logger
from src.utils import load_config, resolve, save_object


class ModelTrainer:
    def __init__(self, config: dict | None = None):
        self.config = config or load_config()

    def train(self, X_train, X_test, y_train, y_test, vectorizer):
        """Train all candidates, keep the best by accuracy, save model + vectorizer."""
        try:
            candidates = {
                "Linear SVM": LinearSVC(),
                "Logistic Regression": LogisticRegression(max_iter=1000),
                "Naive Bayes": MultinomialNB(),
                "Random Forest": RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1),
            }
            rows, fitted = [], {}
            for name, model in candidates.items():
                logger.info("Training %s", name)
                model.fit(X_train, y_train)
                pred = model.predict(X_test)
                fitted[name] = model
                rows.append({
                    "Model": name,
                    "Accuracy": accuracy_score(y_test, pred),
                    "Precision": precision_score(y_test, pred),
                    "Recall": recall_score(y_test, pred),
                    "F1 Score": f1_score(y_test, pred),
                })

            results = pd.DataFrame(rows).sort_values("Accuracy", ascending=False).reset_index(drop=True)
            best_name = results.loc[0, "Model"]
            logger.info("Best model: %s (accuracy %.4f)", best_name, results.loc[0, "Accuracy"])

            paths = self.config["paths"]
            save_object(resolve(paths["model"]), fitted[best_name])
            save_object(resolve(paths["vectorizer"]), vectorizer)
            results.to_csv(resolve(paths["comparison"]), index=False)
            return best_name, results
        except Exception as e:
            raise CustomException(e, sys)
