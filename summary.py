import pandas as pd
from typing import Dict


class ColumnSummary:
    """
    Generates summary metadata about each column:
    - dtype
    - % missing
    - unique counts
    - sample values
    - basic stats for numeric columns
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def generate(self) -> Dict:
        """Build a summary dict for each column."""
        summary = {}

        for col in self.df.columns:
            col_data = self.df[col]

            col_info = {
                "dtype": str(col_data.dtype),
                "missing_percentage": float(col_data.isnull().mean() * 100),
                "unique_values": int(col_data.nunique(dropna=True)),
                "sample_values": self._sample_values(col_data)
            }

            # Add numeric stats
            if pd.api.types.is_numeric_dtype(col_data):
                col_info["stats"] = {
                    "mean": float(col_data.mean()) if col_data.notnull().any() else None,
                    "median": float(col_data.median()) if col_data.notnull().any() else None,
                    "min": float(col_data.min()) if col_data.notnull().any() else None,
                    "max": float(col_data.max()) if col_data.notnull().any() else None,
                }

            summary[col] = col_info

        return summary

    @staticmethod
    def _sample_values(col: pd.Series, limit: int = 5):
        """Return up to 5 unique sample values."""
        unique_vals = col.dropna().unique()
        return [str(v) for v in unique_vals[:limit]]
