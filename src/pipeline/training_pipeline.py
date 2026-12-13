"""Run end to end:  python -m src.pipeline.training_pipeline"""
from src.components.data_ingestion import DataIngestion
from src.components.data_transformation import DataTransformation
from src.components.model_trainer import ModelTrainer
from src.utils import load_config


def run() -> None:
    config = load_config()
    df = DataIngestion(config).load()
    X_train, X_test, y_train, y_test, vec = DataTransformation(config).transform(df)
    best, results = ModelTrainer(config).train(X_train, X_test, y_train, y_test, vec)
    print(results.round(4).to_string(index=False))
    print(f"\nBest model saved: {best}")


if __name__ == "__main__":
    run()
