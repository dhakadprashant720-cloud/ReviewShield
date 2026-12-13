import sys

import pandas as pd

from src.exception import CustomException
from src.logger import logger
from src.utils import load_config, resolve


class DataIngestion:
    def __init__(self, config: dict | None = None):
        self.config = config or load_config()

    def load(self) -> pd.DataFrame:
        try:
            path = resolve(self.config["paths"]["raw_data"])
            logger.info("Reading dataset from %s", path)
            df = pd.read_csv(path)
            before = len(df)
            df = df.drop_duplicates(subset="text").dropna(subset=["text", "label"])
            logger.info("Rows: %d -> %d after dropping duplicates/nulls", before, len(df))
            return df
        except Exception as e:
            raise CustomException(e, sys)
