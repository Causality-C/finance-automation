import pandas as pd
from pathlib import Path
from .base import BasePipeline


class ChaseProcessPipeline(BasePipeline):
    bank = "chase"

    @classmethod
    def from_csv(cls, path: str | Path) -> pd.DataFrame:
        df = pd.read_csv(path)
        # Remove Autopay
        df.columns = df.columns.str.replace(" ", "")
        df = df[~df["Description"].str.lower().str.contains("automatic payment")]
        df["Amount"] = df["Amount"] * -1
        df = df.rename(
            columns={
                "Description": "expense",
                "TransactionDate": "date",
                "Amount": "amount",
            }
        )
        # df = df.drop(["PostDate", "Category", "Type", "Memo"], axis=1)
        return cls.normalize(df, cls.bank)
