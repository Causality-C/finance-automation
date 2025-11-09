import pandas as pd
import numpy as np
from pathlib import Path
from .base import BasePipeline


class C1ProcessPipeline(BasePipeline):
    bank = "c1"

    @classmethod
    def from_csv(cls, path: str | Path) -> pd.DataFrame:
        df = pd.read_csv(path)
        # Remove Autopay
        df.columns = df.columns.str.replace(" ", "")
        df = df[~df["Description"].str.lower().str.contains("automatic payment")]
        # Do Debit + Credit Calc
        for col in ["Debit", "Credit"]:
            df[col] = pd.to_numeric(
                df[col]
                .astype(str)
                .str.replace(r"\s+", "", regex=True)
                .replace({"": np.nan, "nan": np.nan}),
                errors="coerce",
            ).fillna(0.0)
        df["Amount"] = df["Debit"] - df["Credit"]

        df["TransactionDate"] = pd.to_datetime(df["TransactionDate"]).dt.strftime(
            "%m/%d/%Y"
        )
        df = df.rename(
            columns={
                "Description": "expense",
                "TransactionDate": "date",
                "Amount": "amount",
            }
        )
        # df = df.drop(["PostedDate", "Category", "CardNo.", "Debit", "Credit"], axis=1)
        return cls.normalize(df, cls.bank)
