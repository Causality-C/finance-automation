import pandas as pd
from pathlib import Path
from abc import ABC, abstractmethod


class BasePipeline(ABC):
    bank: str

    @classmethod
    @abstractmethod
    def from_csv(cls, path: Path) -> pd.DataFrame:
        """Parse CSV into a standardized DataFrame."""

    @staticmethod
    def normalize(df: pd.DataFrame, bank: str) -> pd.DataFrame:
        """Ensure consistent schema and add a 'bank' column."""
        columns = ["date", "expense", "amount", "bank"]
        for col in columns:
            if col not in df.columns:
                df[col] = None
        df["bank"] = bank
        return df[columns]
