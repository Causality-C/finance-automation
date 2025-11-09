import pandas as pd
from pathlib import Path
from .base import BasePipeline


class AmexProcessPipeline(BasePipeline):
    bank = "amex"

    @classmethod
    def from_csv(cls, path: str | Path) -> pd.DataFrame:
        df = pd.read_csv(path)
        # Remove Autopay
        df.columns = df.columns.str.replace(" ", "")
        df = df[~df["Description"].str.lower().str.contains("autopay")]
        df = df.rename(
            columns={"Description": "expense", "Date": "date", "Amount": "amount"}
        )
        return cls.normalize(df, cls.bank)
